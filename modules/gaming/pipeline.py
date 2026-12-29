"""
Gaming-lore documentary pipeline (production mode "gaming-lore").

  python3 main.py --mode gaming-lore --production <dir>/production.json <command> [options]

Commands, in order (see workflow.py for the approval stages):
  status                      where each stage stands
  check-research              stage 1: validate research.json -> research_review.md
  outline                     stage 2: chapter outline (paid text call, ~cents)
  write                       stage 3: chapter-by-chapter script (paid text calls)
  storyboard                  stage 4: visual list, prompt/IP check, asset rights
  estimate                    stage 5: cost of narration + images (free)
  seed --from <production>    free: reuse identical paid images/narration from another production
  produce                     stages 6-7: narration, images, render, QC (paid)
  preview [--seconds 60]      free: render the opening from cached paid media + local graphics; never spends
  package                     stage 8: description, chapters, sources
  approve <stage>             record owner approval of a stage's current files

--dry-run runs outline/write/produce/package fully offline with fixtures,
placeholder images and silent timed narration; it never needs keys or
approvals and never spends anything. --estimate-only shows what a paid
command would cost and stops before any paid call.
"""
import argparse
import json
import os
import shutil
import sys

from .. import images as images_mod
from .. import narration as narration_mod
from ..costs import BudgetExceeded, CostLedger, image_unit_cost, narration_unit_cost
from ..prompt_lint import lint_prompt
from ..qc import check_video, format_report
from ..utils import load_env, save_json
from . import assembly, provenance, review, workflow
from .config import ConfigError, load_production, word_budget
from .dryrun import synthetic_image, synthetic_narration
from .llm import FixtureLLM, LLMError, OpenAIText
from .packaging import build_package, chapter_card, text_card, reveal_steps, chapter_markers, validate_youtube_chapters
from .research import dossier_markdown, validate_dossier
from .script_engine import (script_estimate, GENERATED_KINDS, assemble_script, chapter_path, outline_prompts,
                            plan_estimate, validate_outline, write_chapters)

DEFAULT_SIZE = (1920, 1080)
DEFAULT_FPS = 30


def _size_fps(prod):
    s = prod["_settings"]
    return tuple(s.get("size", DEFAULT_SIZE)), int(s.get("fps", DEFAULT_FPS))


def _read(prod, name, required=True):
    path = os.path.join(prod["_dir"], name)
    if not os.path.exists(path):
        if required:
            raise SystemExit(f"Missing {name} in {prod['_dir']}")
        return None
    with open(path) as f:
        return json.load(f)


def _write(prod, name, obj):
    path = os.path.join(prod["_dir"], name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if isinstance(obj, str):
        with open(path, "w") as f:
            f.write(obj)
    else:
        save_json(obj, path)
    return path


def _ledger(prod, args):
    return CostLedger(prod["_dir"], run_cap=args.max_run_cost, episode_cap=args.episode_budget,
                      total_cap=args.total_budget)


def _llm(prod, args):
    if args.dry_run:
        fixtures = _read(prod, "fixtures/llm.json")
        return FixtureLLM(fixtures)
    return OpenAIText(prod["_settings"].get("script_model", "gpt-5.4"), _ledger(prod, args))


def _gate(prod, args, stages, purpose):
    if args.dry_run:
        return
    try:
        workflow.require(prod["_dir"], stages, purpose)
    except workflow.NotApproved as e:
        raise SystemExit(str(e))


def _report(title, rep):
    print(f"{title}: {'PASSED' if rep['passed'] else 'FAILED'} "
          f"({len(rep['errors'])} error(s), {len(rep['warnings'])} warning(s))")
    for e in rep["errors"]:
        print(f"  [ERROR] {e if isinstance(e, str) else e['where'] + ': ' + e['detail']}")
    for w in rep["warnings"][:25]:
        print(f"  [warn ] {w if isinstance(w, str) else w['where'] + ': ' + w['detail']}")


# ---------------- stage commands ----------------

def cmd_status(prod, args):
    for s in workflow.status(prod["_dir"]):
        print(f"  {s['stage']} {s['name']:<11} {s['state']}")


def cmd_check_research(prod, args):
    dossier = _read(prod, "research.json")
    rep = validate_dossier(dossier, prod)
    _write(prod, "research_report.json", rep)
    approvals = {"editorial": workflow.is_approved(prod["_dir"], "research"),
                 "production": all(workflow.is_approved(prod["_dir"], st) for st in workflow.REQUIRED_FOR_PAID)}
    _write(prod, "research_review.md", dossier_markdown(dossier, rep, approvals))
    _report("Research check", rep)
    print(f"  Review: {os.path.join(prod['_dir'], 'research_review.md')}")
    return 0 if rep["passed"] else 1


def _valid_dossier(prod):
    dossier = _read(prod, "research.json")
    rep = validate_dossier(dossier, prod)
    if not rep["passed"]:
        _report("Research check", rep)
        raise SystemExit("Fix the research dossier first (check-research).")
    return dossier


def _budget(prod):
    s = prod["_settings"]
    return word_budget(prod["target_minutes"], s.get("words_per_minute", 140),
                       tuple(s.get("words_per_minute_range", (130, 150))))


def cmd_outline(prod, args):
    _gate(prod, args, ["research"], "Writing the outline")
    dossier = _valid_dossier(prod)
    budget = _budget(prod)
    system, user = outline_prompts(prod, dossier, budget)
    llm = _llm(prod, args)
    cost = llm.estimate(system, user, 8000)
    print(f"Outline: 1 text call, estimated ${cost:.2f}")
    if args.estimate_only:
        print("Estimate only: nothing was called or charged.")
        return 0
    try:
        outline = llm.complete_json(system, user, label="outline", max_output_tokens=8000)
    except (LLMError, BudgetExceeded) as e:
        raise SystemExit(str(e))
    rep = validate_outline(outline, dossier, budget)
    _write(prod, "outline.json", outline)
    _report("Outline check", rep)
    return 0 if rep["passed"] else 1


def cmd_write(prod, args):
    _gate(prod, args, ["research", "outline"], "Writing the script")
    dossier = _valid_dossier(prod)
    outline = _read(prod, "outline.json")
    rep = validate_outline(outline, dossier, _budget(prod))
    if not rep["passed"]:
        _report("Outline check", rep)
        raise SystemExit("Fix outline.json first.")
    llm = _llm(prod, args)
    todo = [c for c in outline["chapters"] if not os.path.exists(chapter_path(prod["_dir"], c["id"]))]
    est = script_estimate(llm, prod, dossier, outline, todo) if getattr(llm, "is_paid", False) else \
        {"expected_usd": 0.0, "worst_case_usd": 0.0, "input_tokens": 0}
    print(f"Script: {len(todo)} chapter(s) to write, estimated ${est['expected_usd']:.2f} "
          f"(worst case ${est['worst_case_usd']:.2f}; ~{est['input_tokens']:,} input tokens)")
    if args.estimate_only:
        print("Estimate only: nothing was called or charged.")
        return 0
    try:
        reports = write_chapters(llm, prod, dossier, outline)
    except (LLMError, BudgetExceeded, ValueError) as e:
        raise SystemExit(str(e))
    chapters = []
    for c in outline["chapters"]:
        with open(chapter_path(prod["_dir"], c["id"])) as f:
            chapters.append(json.load(f))
    script = assemble_script(prod, outline, chapters)
    _write(prod, "script.json", script)
    total = sum(r["words"] for r in reports.values())
    wpm = prod["_settings"].get("words_per_minute", 140)
    print(f"Script: {len(script['scenes'])} scenes, {total} words, about {total / wpm:.1f} min at {wpm} wpm")
    for cid, r in reports.items():
        for w in r["warnings"]:
            print(f"  [warn ] {w}")
    _write(prod, "script_review.md", script_markdown(script, dossier))
    return 0


def script_markdown(script, dossier):
    claims = {c["id"]: c for c in dossier["claims"]}
    lines = [f"# {script['title']}: script for review", ""]
    current = None
    for sc in script["scenes"]:
        if sc.get("chapter") != current:
            current = sc.get("chapter")
            lines += ["", f"## {current}: {sc.get('chapter_title', '')}", ""]
        tags = ", ".join(f"{c} ({claims[c]['status']})" for c in sc.get("claim_ids", []) if c in claims)
        lines.append(f"{sc['narration']}  \n*[{tags or 'no claims'}]*\n")
    return "\n".join(lines) + "\n"


# YouTube ad rules (Sep 2026 update): graphic game violence in the first 7 seconds earns no
# ads, 8-15 seconds limited ads; thumbnails are judged separately. Our art is illustrated, but
# keep the opening clean: these words in a visual's prompt during the first 15 s draw a warning.
OPENING_SECONDS = 15
OPENING_RISK_WORDS = ("blood", "gore", "corpse", "dead body", "gun", "shooting", "shoot", "kill", "murder",
                      "chainsaw", "torture", "explosion", "cocaine", "drugs", "syringe", "wound")


def _storyboard(prod, script):
    """Every visual in the script, with checks: generated prompt lint + IP, user asset rights,
    and the ad-safe opening rule."""
    franchise = prod["_franchise"]
    manifest = provenance.load(prod["_dir"])
    errors, warnings, items, used_assets, open_slots = [], [], [], [], {}
    registered = {a["id"] for a in manifest.get("assets", [])
                  if a.get("kind") in ("user_gameplay_video", "user_screenshot")}
    wpm = prod["_settings"].get("words_per_minute", 140)
    t = 0.0
    for sc in script["scenes"]:
        if t < OPENING_SECONDS:
            for v in sc.get("visuals", []):
                hits = [w for w in OPENING_RISK_WORDS if w in (v.get("prompt") or "").lower()]
                if hits:
                    warnings.append(f"{v['id']} (scene {sc['scene_number']}): in the first {OPENING_SECONDS}s, "
                                    f"which YouTube judges strictly for ads; avoid {', '.join(hits)} imagery here")
                if v["kind"] == "user_asset":
                    warnings.append(f"{v['id']} (scene {sc['scene_number']}): gameplay footage in the first "
                                    f"{OPENING_SECONDS}s; make sure it shows no graphic violence")
        t += len(sc["narration"].split()) / wpm * 60
        for v in sc.get("visuals", []):
            item = {"visual_id": v["id"], "scene": sc["scene_number"], "chapter": sc.get("chapter"),
                    "kind": v["kind"]}
            if v["kind"] in GENERATED_KINDS:
                item["prompt"] = v["prompt"]
                e, w = [], []
                lint_prompt(v["id"], v["prompt"], e, w, style_conflicts=(), intensity_level="warning",
                            protected_terms=franchise.get("protected_terms", ()))
                errors += [f"{v['id']} (scene {sc['scene_number']}): {x['rule']}: {x['detail']}" for x in e]
                warnings += [f"{v['id']} (scene {sc['scene_number']}): {x['rule']}: {x['detail']}" for x in w]
            elif v["kind"] == "user_asset":
                item["asset_id"] = v["asset_id"]
                used_assets.append(v["asset_id"])
            elif v["kind"] == "slot":
                item["slot"] = v["slot"]
                if v["slot"] in registered:
                    used_assets.append(v["slot"])
                else:
                    open_slots.setdefault(v["slot"], v.get("want", ""))
            for art in _art_refs(v):
                if art in registered:
                    used_assets.append(art)
                else:
                    open_slots.setdefault(art, "official character art (optional; a drawn tile is used until then)")
            items.append(item)
    rights = provenance.check(prod["_dir"], manifest, sorted(set(used_assets)))
    errors += rights["errors"]
    warnings += rights["warnings"]
    var = review.variety(script)
    return {"visuals": items, "errors": errors, "warnings": warnings, "passed": not errors,
            "open_slots": open_slots, "variety": var}


def _art_refs(v):
    out = []
    def walk(n):
        if isinstance(n, dict):
            if isinstance(n.get("art"), str):
                out.append(n["art"])
            for x in n.values():
                walk(x)
        elif isinstance(n, list):
            for x in n:
                walk(x)
    if v.get("kind") == "text_card":
        walk(v)
    return out


def cmd_storyboard(prod, args):
    script = _read(prod, "script.json")
    sb = _storyboard(prod, script)
    _write(prod, "storyboard.json", sb)
    counts = {}
    for it in sb["visuals"]:
        counts[it["kind"]] = counts.get(it["kind"], 0) + 1
    print(f"Storyboard: {len(sb['visuals'])} visuals {counts}")
    t = sb["variety"]["totals"]
    print(f"Variety: {t.get('new_pictures', 0)} new pictures, {t.get('repeats', 0)} repeats, "
          f"{t.get('reframes', 0)} reframes, {t.get('graphics', 0)} motion graphics, {t.get('cards', 0)} text cards, "
          f"{t.get('footage', 0)} footage, {t.get('footage_slots', 0)} footage slots waiting for clips")
    for w in sb["variety"]["warnings"][:10]:
        print(f"  [vary ] {w}")
    if sb["open_slots"]:
        print(f"Open slots (owner-supplied footage/art; the drawn fallback is used until registered): "
              f"{', '.join(sorted(sb['open_slots']))}")
    _report("Storyboard check", sb)
    return 0 if sb["passed"] else 1


def _estimate(prod, script, args):
    s = prod["_settings"]
    quality = s.get("image_quality", "medium")
    voice = prod.get("voice_id") or os.environ.get("ELEVENLABS_VOICE_ID") or "unset"
    gen = [v for _, v in _gen_list(prod, script)]
    pseudo = [{"scene_number": i + 1} for i in range(len(gen))]
    prompts = {i + 1: v["prompt"] for i, v in enumerate(gen)}
    style = _style(prod)
    iplan = images_mod.plan_images(pseudo, os.path.join(prod["_dir"], "out", "images"), prompts,
                                   use_reference=True, quality=quality, style=style, **_reference(prod)) if gen else \
        {"to_generate": [], "existing": [], "estimate_usd": 0.0}
    nplan = narration_mod.plan_narration(_tts_scenes(script), os.path.join(prod["_dir"], "out", "audio"), voice,
                                         speed=s.get("narration_speed", 1.0))
    total = iplan["estimate_usd"] + nplan["estimate_usd"]
    words = sum(len(sc["narration"].split()) for sc in script["scenes"])
    est = {
        "images": {"generated_visuals": len(gen), "to_generate": len(iplan["to_generate"]),
                   "reused": len(iplan["existing"]), "quality": quality,
                   "unit_usd": image_unit_cost("gpt-image-2", quality, "1536x1024", True),
                   "estimate_usd": round(iplan["estimate_usd"], 2)},
        "narration": {"characters": nplan["characters"], "clips_to_generate": len(nplan["to_generate"]),
                      "estimate_usd": round(nplan["estimate_usd"], 2)},
        "total_usd": round(total, 2),
        "words": words,
        "minutes_at_wpm": round(words / s.get("words_per_minute", 140), 1),
        "limits": {"run": args.max_run_cost, "episode": args.episode_budget, "overall": args.total_budget},
        "note": "Estimates; prices in modules/costs.py. Limits are never raised automatically.",
    }
    return est


def _gen_list(prod, script):
    """Generated pictures in order, with their final prompts (the look's colour note is added only when
    the production sets look_prompts, so existing paid images keep their inputs)."""
    from . import looks
    out = []
    for sc in script["scenes"]:
        for v in sc.get("visuals", []):
            if v["kind"] in GENERATED_KINDS:
                suffix = looks.prompt_suffix(prod, sc.get("chapter"), v)
                out.append((sc, {**v, "prompt": f"{v['prompt']} {suffix}".strip() if suffix else v["prompt"]}))
    return out + [(None, v) for v in _extra_visuals(prod)]


def _style(prod):
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                        prod["_settings"]["style_file"])
    with open(path) as f:
        return f.read().strip()


def _reference(prod):
    """Optional character reference for every generated image: production 'reference_prompt'
    (generated once, paid) or 'reference_image' (your own file, free)."""
    ref_img = prod.get("reference_image")
    if ref_img:
        ref_img = os.path.join(prod["_dir"], ref_img)
    return {"reference_prompt": prod.get("reference_prompt"), "reference_image": ref_img}


def _card_bg(script, card, files):
    """Background for a text card: 'bg_of' (a visual id), else the most recent illustration
    before it in the script ('bg': 'none' for plain black)."""
    if card.get("bg") == "none":
        return None
    by_id = {v["id"]: v for sc in script["scenes"] for v in sc.get("visuals", [])}

    def path_of(vid):
        v = by_id.get(vid)
        while v is not None and v["kind"] == "reuse":
            vid, v = v["of"], by_id.get(v["of"])
        f = files.get(vid)
        return (f["path"] if isinstance(f, dict) else f) if f and not (isinstance(f, dict) and "reveal" in f) else None

    if card.get("bg_of"):
        return path_of(card["bg_of"])
    prev = None
    for sc in script["scenes"]:
        for v in sc.get("visuals", []):
            if v["id"] == card["id"]:
                return path_of(prev) if prev else None
            if v["kind"] in GENERATED_KINDS or v["kind"] == "reuse":
                prev = v["id"]
    return None


def _chapter_transitions(script, specs, fade, end_fade):
    """Dip to black into each chapter card (and out of the shot before it), plus a fade-out at the
    very end. Off unless the mode sets chapter_transition_seconds / end_fade_seconds."""
    def seg(x):
        return dict(x) if isinstance(x, dict) else {"path": x}
    scenes = script["scenes"]
    for i, sc in enumerate(scenes):
        vis = sc.get("visuals", [])
        if fade and vis and vis[0].get("kind") == "chapter_card":
            specs[i]["image_paths"][0] = {**seg(specs[i]["image_paths"][0]), "fade_in": fade}
            if i > 0:
                specs[i - 1]["image_paths"][-1] = {**seg(specs[i - 1]["image_paths"][-1]), "fade_out": fade}
    if end_fade and specs:
        specs[-1]["image_paths"][-1] = {**seg(specs[-1]["image_paths"][-1]), "fade_out": end_fade}


def _norm(w):
    return "".join(ch for ch in w.lower() if ch.isalnum())


def _reveal_segments(steps, card, nar, scene_dur):
    """Times each reveal step to the narration: step k appears when the cue word of row/line k
    is spoken (third item of a row, or 'cues': [...]); without cues, steps split evenly."""
    items = card.get("rows") or card.get("lines") or []
    cues = card.get("cues") or [(r[2] if isinstance(r, (list, tuple)) and len(r) > 2 else None) for r in items]
    words = nar.get("words") or []
    times, wi = [], 0
    for cue in cues:
        t_ = None
        if cue:
            for j in range(wi, len(words)):
                if _norm(cue) in _norm(words[j]["word"]):
                    t_, wi = words[j]["start"], j + 1
                    break
        times.append(t_)
    if not words or len(times) != len(steps) - 1 or any(x is None for x in times):
        return [dict(s_) for s_ in steps]      # no usable cues: the steps split the time evenly
    bounds = [0.0] + [max(0.0, x) for x in times] + [scene_dur]
    out = []
    for k, st in enumerate(steps):
        out.append({**st, "weight": max(bounds[k + 1] - bounds[k], 0.05)})
    return out


def _loudness_report(video, settings):
    from ..render import measure_loudness
    try:
        m = measure_loudness(video)
    except Exception as e:                       # measurement is informational; never fail the render
        return {"error": str(e)}
    target = settings.get("loudness") or {}
    return {**{k: (round(v, 2) if v != float("-inf") else None) for k, v in m.items()}, "target": target}


def _pacing_report(script, nar, total):
    words = sum(len(sc["narration"].split()) for sc in script["scenes"])
    speech = sum(nar[sc["scene_number"]]["duration"] for sc in script["scenes"])
    return {"words": words, "video_seconds": round(total, 2), "speech_seconds": round(speech, 2),
            "words_per_minute_speech": round(words / speech * 60, 1) if speech else None,
            "words_per_minute_overall": round(words / total * 60, 1) if total else None,
            "scenes": len(script["scenes"])}


def _extra_visuals(prod):
    """Generated images that aren't placed in the video (e.g. a thumbnail background), from
    production 'extra_visuals': [{"id", "prompt"}]. Same ledger, cache and provenance as the rest."""
    return [{"kind": "illustration", **v} for v in prod.get("extra_visuals", [])]


def _tts_scenes(script):
    return [{"scene_number": sc["scene_number"], "narration": sc["narration"]} for sc in script["scenes"]]


def cmd_estimate(prod, args):
    script = _read(prod, "script.json")
    est = _estimate(prod, script, args)
    _write(prod, "estimate.json", est)
    print(json.dumps(est, indent=2))
    ledger = _ledger(prod, args)
    try:
        ledger.check_room(est["total_usd"])
        print(f"Fits within the current limits (episode spent so far ~${ledger.episode_spent():.2f}).")
    except BudgetExceeded as e:
        print("Over a limit: " + str(e).replace("Stopping:", "").strip())
        print("Raise --max-run-cost / --episode-budget yourself if you want to go ahead; "
              "the pipeline never raises them.")
    return 0


def cmd_seed(prod, args):
    """Free: reuse already-paid images and narration clips from another production (e.g. the
    production test) wherever their inputs are identical. Matching is by input hash, never by name."""
    if not args.source:
        raise SystemExit("seed needs --from <other production folder>")
    src = args.source
    script = _read(prod, "script.json")
    s = prod["_settings"]
    gen = [v for _, v in _gen_list(prod, script)]
    pseudo = [{"scene_number": i + 1} for i in range(len(gen))]
    prompts = {i + 1: v["prompt"] for i, v in enumerate(gen)}
    img_dir = os.path.join(prod["_dir"], "out", "images")
    plan = images_mod.plan_images(pseudo, img_dir, prompts, use_reference=True,
                                  quality=s.get("image_quality", "medium"), style=_style(prod), **_reference(prod))
    seeded = images_mod.seed_from(os.path.join(src, "out", "images"), img_dir, plan["hashes"])
    src_cache, dst_cache = os.path.join(src, "out", "audio", "cache"), os.path.join(prod["_dir"], "out", "audio", "cache")
    clips = 0
    if os.path.isdir(src_cache):
        os.makedirs(dst_cache, exist_ok=True)
        for name in os.listdir(src_cache):
            if name.endswith((".mp3", ".json")) and not os.path.exists(os.path.join(dst_cache, name)):
                shutil.copyfile(os.path.join(src_cache, name), os.path.join(dst_cache, name))
                clips += name.endswith(".mp3")
    print(f"Seeded {len(seeded)} image(s) ({', '.join(seeded) or 'none'}) and {clips} narration clip(s) "
          f"from {src}. Nothing was charged.")
    return 0


def cmd_produce(prod, args):
    _gate(prod, args, workflow.REQUIRED_FOR_PAID, "Paid production (narration + images)")
    script = _read(prod, "script.json")
    sb = _storyboard(prod, script)
    if not sb["passed"]:
        _report("Storyboard check", sb)
        raise SystemExit("Fix the storyboard problems first.")
    out = os.path.join(prod["_dir"], "out")
    s = prod["_settings"]
    wpm = s.get("words_per_minute", 140)
    manifest = provenance.load(prod["_dir"])
    est = _estimate(prod, script, args)
    print(f"[pre-flight] {est['images']['to_generate']} images + {est['narration']['clips_to_generate']} "
          f"narration clips, estimated ${est['total_usd']:.2f}" + (" (dry run: $0)" if args.dry_run else ""))
    if args.estimate_only:
        print("Estimate only: nothing was generated or charged.")
        return 0
    ledger = _ledger(prod, args)
    if not args.dry_run:
        try:
            ledger.check_room(est["total_usd"])
        except BudgetExceeded as e:
            raise SystemExit(str(e).replace("Stopping:", "Not starting:"))

    # ---- narration ----
    print("[6] Narration" + (" (synthetic)" if args.dry_run else ""))
    tts_scenes = _tts_scenes(script)
    if args.dry_run:
        nar = synthetic_narration(tts_scenes, os.path.join(out, "audio"), wpm=wpm)
    else:
        nar = narration_mod.generate_all_narration(tts_scenes, os.path.join(out, "audio"),
                                                   voice_id=prod.get("voice_id"), ledger=ledger,
                                                   speed=s.get("narration_speed", 1.0))
    nar = {n["scene_number"]: n for n in nar}

    # ---- visuals ----
    print("[6] Visuals" + (" (placeholders)" if args.dry_run else ""))
    gen = _gen_list(prod, script)
    files = {}
    img_dir = os.path.join(out, "images")
    if args.dry_run:
        for sc, v in gen:
            path = synthetic_image(v["prompt"], os.path.join(img_dir, f"{v['id']}.png"))
            files[v["id"]] = path
            provenance.register(prod["_dir"], manifest, v["id"], path, "synthetic_test",
                                "dry-run placeholder", "generated", "pipeline test only")
    elif gen:
        pseudo = [{"scene_number": i + 1} for i in range(len(gen))]
        prompts = {i + 1: v["prompt"] for i, (_, v) in enumerate(gen)}
        res = images_mod.generate_all_images(pseudo, img_dir, prompts=prompts, style=_style(prod),
                                             quality=s.get("image_quality", "medium"),
                                             project_dir=prod["_dir"], ledger=ledger, **_reference(prod))
        for (sc, v), r in zip(gen, res):
            files[v["id"]] = r["image_path"]
            provenance.register(prod["_dir"], manifest, v["id"], r["image_path"], "generated_image",
                                "OpenAI gpt-image-2 via pipeline", "generated",
                                "documentary illustration", notes=v["prompt"][:200])
    size, fps = _size_fps(prod)
    files = assembly.build_files(prod, script, out, files, manifest, size)
    provenance.save(prod["_dir"], manifest)

    # ---- assembly ----
    print("[7] Assembly")
    specs, audio_list, cap_scenes, spans = assembly.timeline(prod, script, nar, files, out,
                                                             reveal_segments=_reveal_segments,
                                                             transitions=_chapter_transitions)
    video = os.path.join(out, "documentary.mp4")
    res, full_audio, ambient, _ = assembly.render(prod, specs, audio_list, cap_scenes, spans, out, video, size, fps,
                                                  srt_path=os.path.join(out, "captions.srt"),
                                                  audio_path=os.path.join(out, "narration_full.mp3"))
    print(f"      {len(res['rendered'])} scene clip(s) rendered, {len(res['reused'])} reused")
    total = res["scene_ends"][-1]
    markers = chapter_markers(script, res["scene_starts"], total)
    qc = check_video(video, expected_size=size, expected_duration=total, duration_tolerance=1.0)
    print(format_report(qc))
    chapter_problems = validate_youtube_chapters(markers)
    report = {"dry_run": args.dry_run, "video": os.path.relpath(video, prod["_dir"]),
              "duration_seconds": total, "chapters": markers, "chapter_problems": chapter_problems,
              "qc": qc, "spent_this_run_usd": round(ledger.run_spent, 4),
              "loudness": _loudness_report(video, s),
              "pacing": _pacing_report(script, nar, total),
              "mix": review.mix_check(full_audio, ambient) if ambient else None}
    _write(prod, "out/qc_report.json", report)
    _write(prod, "out/chapters.json", markers)
    for p in chapter_problems:
        print(f"  [warn ] chapters: {p}")
    print(f"Done: {video} ({total / 60:.1f} min, {len(markers)} chapters)")
    return 0 if qc["passed"] else 1


def _cached_narration(prod, script, scenes):
    """Narration for `scenes` from the paid-clip cache only. Never calls the API: a clip that isn't
    cached stops the preview (nothing is generated or charged)."""
    s = prod["_settings"]
    voice = prod.get("voice_id") or os.environ.get("ELEVENLABS_VOICE_ID")
    if not voice:
        raise SystemExit("preview: set the production's voice_id (or ELEVENLABS_VOICE_ID) to find the cached narration")
    cache = os.path.join(prod["_dir"], "out", "audio", "cache")
    out, missing = {}, []
    for sc in scenes:
        key = narration_mod.cache_key(sc["narration"], voice, speed=s.get("narration_speed", 1.0))
        mp3, js = os.path.join(cache, f"{key}.mp3"), os.path.join(cache, f"{key}.json")
        if not (os.path.exists(mp3) and os.path.exists(js)):
            missing.append(sc["scene_number"])
            continue
        with open(js) as f:
            timing = json.load(f)
        out[sc["scene_number"]] = {"scene_number": sc["scene_number"], "audio_path": mp3,
                                   "duration": timing["duration"], "words": timing["words"]}
    if missing:
        raise SystemExit(f"preview: narration for scene(s) {missing} isn't cached; a preview never generates "
                         f"narration. Nothing was spent.")
    return out


def cmd_preview(prod, args):
    """Free: renders the first --seconds of the documentary from paid media that already exists
    (cached narration and images) plus everything made locally (looks, graphics, captions, score).
    Makes no paid call and needs no API keys; stops if anything paid would be needed."""
    script = _read(prod, "script.json")
    sb = _storyboard(prod, script)
    if not sb["passed"]:
        _report("Storyboard check", sb)
        raise SystemExit("Fix the storyboard problems first.")
    s = prod["_settings"]
    out = os.path.join(prod["_dir"], "out")
    pdir = os.path.join(out, "preview")
    os.makedirs(pdir, exist_ok=True)
    manifest = provenance.load(prod["_dir"])
    size, fps = _size_fps(prod)
    # which scenes: whole scenes until the preview is at least --seconds long
    wpm = s.get("words_per_minute", 140)
    if args.dry_run:
        nar_all = {n["scene_number"]: n for n in synthetic_narration(_tts_scenes(script), os.path.join(out, "audio"),
                                                                       wpm=wpm)}
    else:
        nar_all = _cached_narration(prod, script, script["scenes"])
    upto, t = 0, 0.0
    pause = s.get("pause_seconds", 0.35)
    for sc in script["scenes"]:
        upto += 1
        t += nar_all[sc["scene_number"]]["duration"] + sc.get("pause_after", pause)
        if t >= args.seconds:
            break
    scenes = script["scenes"][:upto]
    nar = nar_all
    # pictures: only already-made ones (by input hash), never generated here
    gen = _gen_list(prod, script)
    files, img_dir = {}, os.path.join(out, "images")
    needed = {v["id"] for sc in scenes for v in sc.get("visuals", [])}
    if args.dry_run:
        for sc, v in gen:
            files[v["id"]] = synthetic_image(v["prompt"], os.path.join(img_dir, f"{v['id']}.png"))
    else:
        pseudo = [{"scene_number": i + 1} for i in range(len(gen))]
        prompts = {i + 1: v["prompt"] for i, (_, v) in enumerate(gen)}
        plan = images_mod.plan_images(pseudo, img_dir, prompts, use_reference=True,
                                      quality=s.get("image_quality", "medium"), style=_style(prod), **_reference(prod))
        have = set(plan["existing"])
        for i, (_, v) in enumerate(gen):
            if f"scene{i + 1:02d}" in have:
                files[v["id"]] = os.path.join(img_dir, f"scene{i + 1:02d}.png")
        by_id = {v["id"]: v for sc in script["scenes"] for v in sc.get("visuals", [])}

        def deps(vid, acc):
            v = by_id.get(vid)
            if not v or vid in acc:
                return acc
            acc.add(vid)
            for k in ("of", "bg_of"):
                if v.get(k):
                    deps(v[k], acc)
            for art in json.dumps(v).split('"image": "')[1:]:
                deps(art.split('"')[0], acc)
            return acc
        want = set()
        for vid in needed:
            deps(vid, want)
        missing = sorted(vid for vid in want if by_id[vid]["kind"] in GENERATED_KINDS and vid not in files)
        if missing:
            raise SystemExit(f"preview: picture(s) {missing} would need paid generation; a preview never generates. "
                             f"Nothing was spent.")
    files = assembly.build_files(prod, script, out, files, manifest, size)
    provenance.save(prod["_dir"], manifest)
    specs, audio_list, cap_scenes, spans = assembly.timeline(prod, script, nar, files, out, upto=upto,
                                                             reveal_segments=_reveal_segments,
                                                             transitions=_chapter_transitions)
    specs[-1]["image_paths"][-1] = {**specs[-1]["image_paths"][-1], "fade_out": s.get("end_fade_seconds", 1.0) or 1.0}
    video = os.path.join(pdir, "preview.mp4")
    res, full_audio, ambient, caps = assembly.render(prod, specs, audio_list, cap_scenes, spans, out, video, size, fps)
    total = res["scene_ends"][-1]
    qc = check_video(video, expected_size=size, expected_duration=total, duration_tolerance=1.0)
    print(format_report(qc))
    # review aids
    starts = res["scene_starts"]
    ends = res["scene_ends"]
    shots, labels = [], []
    for st, en, sc in zip(starts, ends, scenes):           # start and end of every scene (reveals show at the end)
        for x in (min(st + 0.6, total - 0.1), max(en - 0.45, st + 0.1)):
            shots.append(x)
            labels.append(f"{x:.1f}s scene {sc['scene_number']}")
    sheet = review.contact_sheet(review.frames(video, shots, os.path.join(pdir, "frames"), width=400),
                                 os.path.join(pdir, "contact_sheet.png"), cols=4, labels=labels)
    cap_times = [c["start"] + 0.3 for c in caps[:: max(1, len(caps) // 4)]][:4]
    mobile = review.contact_sheet(review.frames(video, cap_times, os.path.join(pdir, "mobile"), width=390),
                                  os.path.join(pdir, "captions_phone_390px.png"), cols=2,
                                  labels=[f"{x:.1f}s at phone size (390 px wide)" for x in cap_times])
    # look samples: each world's look on one of its own pictures, original beside graded
    from . import looks as looks_mod
    samples, seen = [], set()
    for sc in scenes:
        for v in sc.get("visuals", []):
            lk = looks_mod.look_for(prod, sc.get("chapter"), v)
            src = files.get(v.get("bg_of") or v.get("of") or v["id"], {})
            src = src.get("path") if isinstance(src, dict) else None
            if lk != "neutral" and lk not in seen and src and src.endswith(".png") and "/images/" in src:
                seen.add(lk)
                samples += [src, looks_mod.graded_path(src, lk, os.path.join(out, "graded"))]
    look_sheet = None
    if samples:
        small = []
        for i, p_ in enumerate(samples):
            q = os.path.join(pdir, "frames", f"look_{i:02d}.png")
            from PIL import Image as _I
            _I.open(p_).convert("RGB").resize((480, 320)).save(q)
            small.append(q)
        look_sheet = review.contact_sheet(small, os.path.join(pdir, "look_samples.png"), cols=2,
                                          labels=[("original" if i % 2 == 0 else "graded") for i in range(len(small))])
    cap_cfg = s.get("captions", {})
    report = {"dry_run": args.dry_run, "video": os.path.relpath(video, prod["_dir"]), "scenes": len(scenes),
              "duration_seconds": round(total, 2), "qc": qc, "spent_usd": 0.0,
              "loudness": _loudness_report(video, s), "mix": review.mix_check(full_audio, ambient) if ambient else None,
              "captions": review.caption_check(cap_cfg.get("font_size", 44), size[0], cap_cfg.get("bg_alpha", 145)),
              "listen_for": review.watch_words({"scenes": scenes}, nar, starts, prod.get("watch_names", ())),
              "variety": review.variety({"scenes": scenes}),
              "open_slots": sb["open_slots"],
              "review_images": [os.path.relpath(x, prod["_dir"]) for x in (sheet, mobile, look_sheet) if x]}
    _write(prod, "out/preview/preview_report.json", report)
    print(json.dumps({k: report[k] for k in ("duration_seconds", "loudness", "mix", "captions")}, indent=2))
    print(f"Preview: {video} ({total:.1f}s, {len(scenes)} scenes). Nothing was spent.")
    return 0 if qc["passed"] else 1


def cmd_package(prod, args):
    _gate(prod, args, ["assembly"], "The publishing package")
    script = _read(prod, "script.json")
    dossier = _read(prod, "research.json")
    report = _read(prod, "out/qc_report.json")
    manifest = provenance.load(prod["_dir"])
    used = [v["asset_id"] for sc in script["scenes"] for v in sc.get("visuals", []) if v["kind"] == "user_asset"]
    rights = provenance.check(prod["_dir"], manifest, used, for_publication=True)
    build_package(prod, script, dossier, report["chapters"], manifest, os.path.join(prod["_dir"], "publish"))
    _report("Publication rights check", rights)
    print(f"Package written to {os.path.join(prod['_dir'], 'publish')}")
    if report.get("dry_run"):
        print("DRY RUN package: built from placeholders; not publishable.")
    print("Publishing itself is never automatic: upload only after you approve the 'publishing' stage.")
    return 0 if rights["passed"] or report.get("dry_run") else 1


def cmd_approve(prod, args):
    try:
        e = workflow.approve(prod["_dir"], args.stage, note=args.note or "")
    except (workflow.NotApproved, ValueError) as ex:
        raise SystemExit(str(ex))
    print(f"Approved {args.stage} at {e['at']}")
    return 0


COMMANDS = {"status": cmd_status, "check-research": cmd_check_research, "outline": cmd_outline,
            "write": cmd_write, "storyboard": cmd_storyboard, "estimate": cmd_estimate,
            "produce": cmd_produce, "preview": cmd_preview, "seed": cmd_seed, "package": cmd_package,
            "approve": cmd_approve}


def main(argv):
    load_env()
    p = argparse.ArgumentParser(prog="main.py --mode gaming-lore",
                                description="Gaming-lore documentary pipeline")
    p.add_argument("--mode", choices=["gaming-lore"], default="gaming-lore")
    p.add_argument("--production", required=True, help="Path to the documentary's production.json")
    p.add_argument("command", choices=sorted(COMMANDS))
    p.add_argument("stage", nargs="?", help="For 'approve': the stage name")
    p.add_argument("--note", help="For 'approve': optional note")
    p.add_argument("--dry-run", action="store_true",
                   help="Offline: fixtures, placeholder images, silent narration; never spends")
    p.add_argument("--from", dest="source", help="For 'seed': the production folder to reuse paid media from")
    p.add_argument("--estimate-only", action="store_true", help="Show the cost, make no paid calls")
    p.add_argument("--seconds", type=float, default=60, help="For 'preview': length of the opening to render")
    p.add_argument("--max-run-cost", type=float, default=5.00)
    p.add_argument("--episode-budget", type=float, default=10.00)
    p.add_argument("--total-budget", type=float, default=250.00)
    args = p.parse_args(argv)
    if args.command == "approve" and not args.stage:
        p.error("approve needs a stage: " + ", ".join(workflow.STAGES))
    try:
        prod = load_production(args.production)
    except ConfigError as e:
        raise SystemExit(f"production.json: {e}")
    return COMMANDS[args.command](prod, args) or 0
