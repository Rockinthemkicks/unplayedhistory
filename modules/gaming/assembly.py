"""
Visual resolution and assembly shared by `produce` (the paid run) and `preview` (free).

  build_files()  turns the script's visuals into renderable files: chapter cards (in the chapter's
                 look), typography and motion graphics, owner-supplied slots, and reused pictures.
  assemble()     builds the timeline for a range of scenes (grading every picture with its look,
                 animating reveals), the captions, the score, and renders, normalises and checks it.

Grading, graphics, captions and the score are all made locally: nothing here makes a paid call.
"""
import os

from ..assemble import concat_audio, generate_silence
from ..caption_images import render_all_captions
from ..captions import build_caption_cues, write_srt
from ..render import render_episode
from . import graphics, looks, provenance, score as score_mod
from .packaging import chapter_card, reveal_steps, text_card
from .script_engine import GENERATED_KINDS

BLEND_SECONDS = 0.3      # cross-dissolve between reveal steps (how graphics "animate")
BLEND_FRAMES = 3


def _seg(x):
    return dict(x) if isinstance(x, dict) else {"path": x}


def _source_path(files, by_id, vid):
    """The raw picture behind a visual id (following reuses); None for cards/clips/unknown."""
    seen = set()
    v = by_id.get(vid)
    while v is not None and v["kind"] == "reuse" and vid not in seen:
        seen.add(vid)
        vid, v = v["of"], by_id.get(v["of"])
    if v is None or v["kind"] not in GENERATED_KINDS:
        return None
    f = files.get(vid)
    return (f["path"] if isinstance(f, dict) else f) if f else None


def _registered(manifest, prod_dir):
    return {a["id"]: os.path.join(prod_dir, a["path"]) for a in manifest.get("assets", [])
            if a.get("kind") in ("user_gameplay_video", "user_screenshot")
            and os.path.exists(os.path.join(prod_dir, a["path"]))}


def _resolve_graphic(spec, files, by_id, prod, look, grade_dir, owner_assets):
    """Fills in the pictures a motion graphic refers to: 'image' (a visual id, graded with the item's
    look) and 'art' (an owner-registered slot, used as is)."""
    def walk(node, inherited):
        if isinstance(node, dict):
            lk = node.get("look") or inherited
            if isinstance(node.get("image"), str):
                src = _source_path(files, by_id, node["image"])
                node["_image_path"] = looks.graded_path(src, lk, grade_dir) if src else None
            if isinstance(node.get("art"), str):
                node["_art_path"] = owner_assets.get(node["art"])
            for k, v in list(node.items()):
                if not k.startswith("_"):
                    walk(v, lk)
        elif isinstance(node, list):
            for v in node:
                walk(v, inherited)
    walk(spec, look)
    return spec


def _card_bg(script, card, files, by_id):
    """Background for a text card: 'bg_of' (a visual id), else the most recent picture before it
    ('bg': 'none' for plain)."""
    if card.get("bg") == "none":
        return None
    if card.get("bg_of"):
        return _source_path(files, by_id, card["bg_of"])
    prev = None
    for sc in script["scenes"]:
        for v in sc.get("visuals", []):
            if v["id"] == card["id"]:
                return _source_path(files, by_id, prev) if prev else None
            if v.get("show") is False:
                continue                       # a hidden definition is never a background
            if v["kind"] in GENERATED_KINDS or v["kind"] == "reuse":
                prev = v["id"]
    return None


def build_files(prod, script, out, files, manifest, size):
    """files: {visual id: path} for generated pictures (paid or placeholders). Returns the full map,
    entries {"path", "motion", "grade": bool} or {"reveal": [...]} for revealed cards."""
    by_id = {v["id"]: v for sc in script["scenes"] for v in sc.get("visuals", [])}
    grade_dir = os.path.join(out, "graded")
    owner = _registered(manifest, prod["_dir"])
    resolved = {vid: {"path": p, "motion": by_id.get(vid, {}).get("motion"), "grade": True}
                for vid, p in files.items()}
    first_pic = {}           # chapter -> (picture id, its look): the chapter card's background
    for sc in script["scenes"]:
        for v in sc.get("visuals", []):
            if v.get("show") is False:
                continue
            if v["kind"] in GENERATED_KINDS or v["kind"] == "reuse":
                first_pic.setdefault(sc.get("chapter"), (v["id"], looks.look_for(prod, sc.get("chapter"), v)))
            elif v["kind"] == "text_card" and v.get("style") == "frame" and v.get("bg_of"):
                first_pic.setdefault(sc.get("chapter"), (v["bg_of"], looks.look_for(prod, sc.get("chapter"), v)))
    for sc in script["scenes"]:
        ch = sc.get("chapter")
        for v in sc.get("visuals", []):
            look = looks.look_for(prod, ch, v)
            if v["kind"] == "chapter_card":
                num = int((ch or "ch00")[2:])
                pic, pic_look = first_pic.get(ch, (None, look))
                bg = _source_path(files, by_id, pic) if pic and (look != "neutral" or prod.get("chapter_looks")) else None
                path = chapter_card(num, sc.get("chapter_title", ""), os.path.join(out, "cards", f"{v['id']}.png"),
                                    size=size, look=None if look == "neutral" and not bg else look,
                                    bg_path=looks.graded_path(bg, pic_look, grade_dir) if bg else None)
                resolved[v["id"]] = {"path": path, "motion": "none"}
                provenance.register(prod["_dir"], manifest, v["id"], path, "chapter_card",
                                    "made locally by the pipeline", "generated", "chapter title card")
            elif v["kind"] == "text_card":
                bg = _card_bg(script, v, files, by_id)
                spec = {**v, "_look": look, "_bg_path": looks.graded_path(bg, look, grade_dir) if bg else None}
                if v.get("style") in graphics.STYLES:
                    _resolve_graphic(spec, files, by_id, prod, look, grade_dir, owner)
                if v.get("reveal"):
                    paths = [text_card(st, os.path.join(out, "cards", f"{v['id']}_{k}.png"), size=size)
                             for k, st in enumerate(reveal_steps(spec))]
                    steps_ = [{"path": p_, "motion": v.get("motion") or "none"} for p_ in paths]
                    lead = v.get("lead_in")
                    if lead and _source_path(files, by_id, lead["image"]):
                        # cinematic first: the picture plays until the cue word, then the graphic dissolves in
                        src = _source_path(files, by_id, lead["image"])
                        steps_[0] = {"path": looks.graded_path(src, lead.get("look") or look, grade_dir),
                                     "motion": lead.get("motion", "zoom_in")}
                    resolved[v["id"]] = {"reveal": steps_}
                    path = paths[-1]
                else:
                    path = text_card(spec, os.path.join(out, "cards", f"{v['id']}.png"), size=size)
                    resolved[v["id"]] = {"path": path, "motion": v.get("motion", "zoom_in")}
                provenance.register(prod["_dir"], manifest, v["id"], path, "chapter_card",
                                    "made locally by the pipeline", "generated", "documentary typography")
            elif v["kind"] == "user_asset":
                assets = {a["id"]: a for a in manifest["assets"]}
                resolved[v["id"]] = {"path": os.path.join(prod["_dir"], assets[v["asset_id"]]["path"]),
                                     "motion": v.get("motion")}
            elif v["kind"] == "slot" and v["slot"] in owner:
                resolved[v["id"]] = {"path": owner[v["slot"]], "motion": v.get("motion")}
    for sc in script["scenes"]:
        for v in sc.get("visuals", []):
            if v["kind"] == "reuse":
                src = resolved.get(v["of"])
                if src is None:
                    raise SystemExit(f"{v['id']}: reuses {v.get('of')!r}, which has no file")
                if "reveal" in src:
                    src = src["reveal"][-1]  # reusing a revealed card shows it complete
                resolved[v["id"]] = {"path": src["path"], "motion": v.get("motion"), "grade": src.get("grade", False)}
    return resolved


def _with_blends(segs, out_dir):
    """Inserts short cross-dissolves between reveal steps so graphics build on screen."""
    if len(segs) < 2:
        return segs
    if any(s.get("weight") is None for s in segs):
        return segs
    out = [segs[0]]
    for prev, cur in zip(segs, segs[1:]):
        if cur["weight"] > BLEND_SECONDS * 2:
            for p in graphics.blend_frames(prev["path"], cur["path"], out_dir, BLEND_FRAMES):
                out.append({"path": p, "motion": "none", "weight": BLEND_SECONDS / BLEND_FRAMES})
            cur = {**cur, "weight": cur["weight"] - BLEND_SECONDS}
        out.append(cur)
    return out


def timeline(prod, script, nar, files, out, upto=None, reveal_segments=None, transitions=None):
    """Per-scene render specs for scenes [0, upto). Returns (specs, audio_list, cap_scenes, chapter spans)."""
    s = prod["_settings"]
    pause = s.get("pause_seconds", 0.35)
    scenes = script["scenes"][:upto] if upto else script["scenes"]
    last = len(script["scenes"]) - 1
    grade_dir = os.path.join(out, "graded")
    silences = {}

    def silence_for(sec):
        key = round(sec, 2)
        if key not in silences:
            path = os.path.join(out, "audio", f"pause_{key:.2f}.mp3")
            silences[key] = generate_silence(key, path) or path
        return silences[key]

    audio_list, specs, cap_scenes, spans, t = [], [], [], [], 0.0
    for i, sc in enumerate(scenes):
        n = nar[sc["scene_number"]]
        gap = sc.get("pause_after", pause if i < last else 0)
        dur = n["duration"] + gap
        audio_list.append(n["audio_path"])
        if gap > 0:
            audio_list.append(silence_for(gap))
        segs = []
        for v in sc.get("visuals", []):
            if v.get("show") is False:
                continue
            f = files.get(v["id"])
            if f is None:
                continue
            if "reveal" in f:
                segs += _with_blends(reveal_segments(f["reveal"], v, n, dur), os.path.join(out, "cards"))
            else:
                seg = {k: f[k] for k in ("path", "motion") if f.get(k) is not None}
                if f.get("grade"):
                    seg["path"] = looks.graded_path(f["path"], looks.look_for(prod, sc.get("chapter"), v), grade_dir)
                if v.get("weight"):
                    seg["weight"] = float(v["weight"])
                segs.append(seg)
        if not segs:
            raise SystemExit(f"scene {sc['scene_number']} has no usable visual")
        if any("weight" in x for x in segs) and not all("weight" in x for x in segs):
            rest = max(dur - sum(x.get("weight", 0) for x in segs), 0.1)
            k = sum(1 for x in segs if "weight" not in x)
            segs = [x if "weight" in x else {**x, "weight": rest / k} for x in segs]
        specs.append({"image_paths": segs, "duration": dur})
        cap_scenes.append({"start": t, "words": n["words"], "duration": n["duration"], "text": sc["narration"]})
        ch = sc.get("chapter")
        if spans and spans[-1][2] == ch:
            spans[-1][1] = t + dur
        else:
            spans.append([t, t + dur, ch])
        t += dur
    if transitions:
        transitions({"scenes": scenes}, specs, s.get("chapter_transition_seconds", 0), s.get("end_fade_seconds", 0))
    return specs, audio_list, cap_scenes, spans


def score_for(prod, spans, total, out):
    """The production's background audio: the original per-world score (production "score": true),
    else a registered ambient asset, else none. Returns the renderer's ambient dict or None."""
    s = prod["_settings"]
    manifest = provenance.load(prod["_dir"])
    if prod.get("score"):
        sections = [(a, b, looks.get(looks.look_for(prod, ch)).get("score", "neutral")) for a, b, ch in spans]
        path = score_mod.build_score(sections, total, os.path.join(out, "score"))
        provenance.register(prod["_dir"], manifest, "score", path, "licensed_music",
                            "Original score made by the pipeline (modules/gaming/score.py)", "owned",
                            "background score under narration",
                            license_ref="own work: synthesized tones and noise, no samples")
        provenance.save(prod["_dir"], manifest)
        return {"path": path, "gain_db": s.get("ambient_gain_db", -26)}
    bed = s.get("ambient_asset_id") or prod.get("ambient_asset_id")
    if bed:
        assets = {a["id"]: a for a in manifest["assets"]}
        if bed not in assets or assets[bed]["kind"] not in ("licensed_music", "licensed_sfx"):
            raise SystemExit(f"ambient asset {bed!r} must be licensed audio in assets/provenance.json")
        return {"path": os.path.join(prod["_dir"], assets[bed]["path"]), "gain_db": s.get("ambient_gain_db", -26)}
    return None


def render(prod, specs, audio_list, cap_scenes, spans, out, video, size, fps, srt_path=None, audio_path=None):
    s = prod["_settings"]
    full_audio = audio_path or os.path.splitext(video)[0] + "_narration.mp3"
    concat_audio(audio_list, full_audio)
    cap_cfg = s.get("captions", {})
    cues = build_caption_cues(cap_scenes, max_words=cap_cfg.get("max_words", 7),
                              max_chars=cap_cfg.get("max_chars", 42), uppercase=cap_cfg.get("uppercase", False),
                              phrased=cap_cfg.get("phrased", True))
    cap_dir = os.path.join(out, "captions" if not srt_path or srt_path.endswith("captions.srt") else
                           os.path.splitext(os.path.basename(video))[0] + "_captions")
    caps = render_all_captions(cues, cap_dir, font_size=cap_cfg.get("font_size", 44),
                               **({"bg_alpha": cap_cfg["bg_alpha"]} if cap_cfg.get("bg_alpha") else {}))
    write_srt(cues, srt_path or os.path.splitext(video)[0] + ".srt")
    total = sum(sp["duration"] for sp in specs)
    ambient = score_for(prod, spans, total, out)
    res = render_episode(specs, full_audio, caps, video, os.path.join(out, "render_cache"), size=size,
                         fps=fps, motion=s.get("motion", "kenburns"),
                         bottom_margin_frac=cap_cfg.get("bottom_margin_frac", -0.06),
                         ambient=ambient, loudness=s.get("loudness"))
    return res, full_audio, ambient, caps
