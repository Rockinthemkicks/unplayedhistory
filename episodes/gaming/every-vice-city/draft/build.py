"""Episode 3 builder: "Every Vice City" (1997, 1986 and GTA VI: three cities, one name, three universes).
Writes research.json, outline.json, script.json and SOURCES.md for the production (offline, free).

Research: Claude (agent), 2026-12-08, from pages fetched or search results read in that session. Passages are
pulled verbatim from draft/research_A.json and draft/research_C.json (the research notes, every passage returned by
a web tool in that session; paraphrases are marked PARAPHRASE), plus a few pages Claude fetched directly (below).
Tommy's arrival claims are carried over from episode 2's dossier with their sources and evidence.

Experiment (channel/playbook.md, 2026-12-08): a 20-25 s cold open that goes straight into the story, instead of
the 35-40 s hook. Everything else follows the episode 2 house style.
Run from the repo root: python3 episodes/gaming/every-vice-city/draft/build.py"""
import json, os, sys
sys.path.insert(0, os.getcwd())
from modules.gaming.config import load_production
from modules.gaming import graphics
from modules.gaming.packaging import sources_markdown
from modules.gaming.research import validate_dossier
from modules.gaming.script_engine import (validate_chapter, validate_outline, outline_dependencies, word_budget,
                                          assemble_script)

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.dirname(HERE)
EP2 = os.path.join(os.path.dirname(EP), "every-3d-protagonist")
TODAY = "2026-12-08"
NOTES = {k: json.load(open(os.path.join(HERE, f"research_{k}.json"))) for k in ("A", "C")}

# ---------------------------------------------------------------- sources
# key in the research notes -> (source id, type)
SRC_KEYS = [
    ("A", "wiki-gta1-wikiwand", "S01"), ("A", "gtawiki-gta1", "S02"), ("A", "gr-history-2008", "S03"),
    ("A", "gr-making-gta-2017", "S04"), ("A", "engadget-racenchase-2011", "S05"), ("A", "wiki-gtavc", "S06"),
    ("A", "fandom-gtavc", "S07"), ("A", "gr-vc-making-2023", "S08"), ("A", "npd-2002-nwr", "S09"),
    ("A", "svg-vc-return-2023", "S10"), ("A", "wiki-vcs", "S11"), ("A", "warpzoned-2011", "S12"),
    ("A", "gtawiki-universes", "S13"), ("A", "gamerant-universes", "S14"),
    ("C", "axios-gtav-10", "S20"), ("C", "tnw-gtav-date", "S21"), ("C", "nme-underway", "S22"),
    ("C", "wikiwand-gta6", "S23"), ("C", "gamedev-leak", "S24"), ("C", "axios-leak", "S25"),
    ("C", "guinness-24h", "S26"), ("C", "kotaku-90m", "S27"), ("C", "gamespot-t1", "S28"),
    ("C", "gematsu-t2", "S29"), ("C", "gi-six-areas", "S30"), ("C", "gr-leonida", "S31"),
    ("C", "gi-delay-may26", "S32"), ("C", "fortune-delay", "S33"), ("C", "gematsu-nov19", "S34"),
    ("C", "techradar-nov19", "S35"), ("C", "ibt-pc", "S36"), ("C", "ggrecon-379", "S37"), ("C", "globe-379", "S38"),
    ("C", "itechpost-hd", "S39"), ("C", "gtawiki-vc-hd", "S40"), ("C", "gizmodo-portal", "S41"),
    ("C", "80lv-portal", "S42"), ("C", "dlcompare-portal", "S43"), ("C", "dexerto-t2-eggs", "S44"),
    ("C", "gr-21years", "S45"), ("C", "mnt-20-landmarks", "S46"), ("C", "gtaboom-miami", "S47"),
]
SID = {}
SOURCES = []
TYPE_OF_FAMILY = {"official": "official", "community": "community"}
for note, key, sid in SRC_KEYS:
    s = next(x for x in NOTES[note]["sources"] if x["key"] == key)
    fam = s["family"]
    if key == "guinness-24h":
        fam = "press"   # a records body, not the publisher: counted as reputable secondary, not 'official'
    SID[key] = sid
    how = ("Fetched by Claude on 2026-12-08 (WebFetch summary of the page)." if s["how_read"] == "fetched"
           else "Search-result title/snippet only, read by Claude on 2026-12-08.")
    SOURCES.append({"id": sid, "type": TYPE_OF_FAMILY.get(fam, "secondary"), "family": fam, "title": s["title"],
                    "url": s["url"], "accessed": TODAY, "verified": False, "read_by_assistant": TODAY,
                    "notes": how + (f" Published {s['published']}." if s.get("published") else "") +
                             " Not checked by a human."})


def own(sid, key, title, url, family, published):
    SID[key] = sid
    SOURCES.append({"id": sid, "type": "secondary", "family": family, "title": title, "url": url, "accessed": TODAY,
                    "verified": False, "read_by_assistant": TODAY,
                    "notes": f"Fetched by Claude on 2026-12-08 (WebFetch summary). Published {published}. "
                             "Not checked by a human."})


own("S50", "kotaku-26", "Kotaku - 26 GTA 6 screenshot comparisons showing how much things have changed since Vice City",
    "https://kotaku.com/26-gta-6-screenshot-comparisons-showing-how-much-things-have-changed-since-vice-city-2000729444",
    "press", "2026-08-28")
own("S51", "gamedev-379", "Game Developer - Grand Theft Auto VI is officially the biggest video game launch ever",
    "https://www.gamedeveloper.com/business/grand-theft-auto-vi-is-officially-the-biggest-video-game-launch-ever",
    "press", "2026-11-20")
own("S52", "pcgamer-map", "PC Gamer - Charting the GTA 6 map: Vice City, Ambrosia, and everything in between",
    "https://www.pcgamer.com/games/grand-theft-auto/gta6-map", "press", "last updated 2026-08-18")
own("S53", "fandom-2dvc", "GTA Wiki (Fandom) - Vice City (2D Universe)", "https://gta.fandom.com/wiki/Vice_City_(2D_Universe)",
    "fan_wiki", "unknown")


def game(id, title, locator):
    return {"id": id, "type": "primary_game", "family": "game", "title": title, "locator": locator, "accessed": TODAY,
            "verified": False, "notes": "Not checked in-game (the agent has no copies). Locator from wiki pages."}


SOURCES += [game("S90", "Grand Theft Auto (1997) - the Vice City level", "GTA (1997): Vice City levels and city map"),
            game("S91", "Grand Theft Auto: Vice City (2002)", "Vice City: opening cutscene and 'In the Beginning...'"),
            game("S92", "Grand Theft Auto: Vice City Stories (2006)", "Vice City Stories: opening missions")]


def P(note_claim, key, contains=None):
    """A passage exactly as recorded in the research notes (claim id in the notes, source key)."""
    note = NOTES["A"] if note_claim[0] in "AB" else NOTES["C"]
    c = next(x for x in note["claims"] if x["id"] == note_claim)
    for e in c["evidence"]:
        if e["source"] == key and (contains is None or contains in e["passage"]):
            return (SID[key], e["passage"])
    raise KeyError(f"{note_claim}/{key}/{contains}")


def O(key, passage):
    """A passage from a page Claude fetched directly in this session."""
    return (SID[key], passage)


def claim(id, text, status, evidence, games=(), continuity=None, spoiler="none", extra_sids=()):
    sids = []
    for s, _ in evidence:
        if s not in sids:
            sids.append(s)
    ev = [{"source_id": s, "status": "matched", "passage": p, "accessed": TODAY} for s, p in evidence]
    for s in extra_sids:
        sids.append(s)
        ev.append({"source_id": s, "status": "discovered"})
    c = {"id": id, "text": text, "status": status, "games": list(games), "source_ids": sids, "spoiler": spoiler,
         "evidence": ev}
    c["continuity"] = continuity
    return c


CLAIMS = [
    # ---- 2D (1997)
    claim("C01", "Grand Theft Auto was a 1997 top-down game developed by DMA Design and published by BMG Interactive; "
          "its PC version came out in Europe on 28 November 1997.", "real_world_fact",
          [P("A1", "wiki-gta1-wikiwand", "developed by DMA"), P("A1", "wiki-gta1-wikiwand", "28 November"),
           P("A1", "wiki-gta1-wikiwand", "top-down"), P("A1", "gtawiki-gta1"), P("A1", "gr-history-2008")], ["gta1"]),
    claim("C02", "Grand Theft Auto began as a DMA Design cops-and-robbers concept called Race'n'Chase.", "real_world_fact",
          [P("A3", "engadget-racenchase-2011"), P("A3", "gr-making-gta-2017"), P("A3", "gtawiki-gta1"),
           P("A3", "wiki-gta1-wikiwand")], ["gta1"]),
    claim("C03", "The 1997 game's three cities were Liberty City, San Andreas and Vice City, modelled on New York, "
          "San Francisco and Miami.", "confirmed_canon",
          [P("A2", "wiki-gta1-wikiwand"), P("A2", "gtawiki-gta1"), P("A2", "gr-history-2008")], ["gta1"], "2D",
          extra_sids=["S90"]),
    claim("C04", "The 1997 Vice City's districts include Vice Beach, Felicity, Little Dominica and Little Bogota.",
          "confirmed_canon",
          [O("fandom-2dvc", "Miami Beach, Western Miami, Fort Lauderdale, and surrounding areas are depicted as \"Vice Beach\"."),
           O("fandom-2dvc", "North Miami Beach and the Central Business District have been tagged as \"Felicity\"."),
           O("fandom-2dvc", "Eastern Vice City is made up of Miramire, Coral City, Greek Heights, Little Dominica, "
                            "Little Bogota and Richman Heights")], ["gta1"], "2D", extra_sids=["S90"]),
    claim("C05", "In a December 2011 fan Q&A, Rockstar said its 'universes' are its worlds interpreted at different "
          "definitions, 2D, 3D and high definition, and that it didn't believe any GTA III characters could exist in "
          "the GTA IV universe.", "real_world_fact",
          [P("B6", "warpzoned-2011", "universes"), P("B6", "warpzoned-2011", "GTA4 universe"),
           P("B6", "gtawiki-universes")]),
    claim("C06", "The 2D, 3D and HD universes share names of places and cars but otherwise exist independently; the "
          "HD universe started with GTA IV in 2008.", "real_world_fact",
          [P("A4", "gamerant-universes"), P("B6", "gamerant-universes"), P("A4", "gtawiki-universes", "separate"),
           P("A4", "svg-vc-return-2023")]),
    # ---- 3D (1986 / 2002)
    claim("C07", "Grand Theft Auto: Vice City was developed by Rockstar North, published by Rockstar Games, and released "
          "on PlayStation 2 in October 2002.", "real_world_fact",
          [P("B1", "wiki-gtavc", "developed by"), P("B1", "wiki-gtavc", "29 October"), P("B1", "fandom-gtavc")], ["gtavc"]),
    claim("C08", "Vice City (2002) is set in 1986 in a Vice City based heavily on Miami.", "confirmed_canon",
          [P("B2", "wiki-gtavc"), P("B2", "fandom-gtavc"), P("B2", "gr-history-2008")], ["gtavc"], "3D", extra_sids=["S91"]),
    claim("C09", "Vice City began as a planned add-on with about a year of development and grew into a full game; "
          "technical director Obbe Vermeij called that year probably the most stressful he had at Rockstar.",
          "real_world_fact", [P("B4", "gr-vc-making-2023", "add-on")], ["gtavc"]),
    claim("C10", "The team made research trips to Miami shortly after finishing GTA III.", "real_world_fact",
          [P("B4", "wiki-gtavc", "research trips")], ["gtavc"]),
    claim("C11", "The film Scarface (1983) and the TV series Miami Vice (1984-1989) were major influences on Vice City.",
          "real_world_fact",
          [P("B3", "wiki-gtavc", "Scarface"), P("B3", "wiki-gtavc", "Miami Vice"), P("B3", "fandom-gtavc"),
           P("B3", "gr-history-2008")], ["gtavc"]),
    claim("C12", "Ray Liotta voiced Vice City's protagonist, Tommy Vercetti.", "real_world_fact",
          [P("B4", "wiki-gtavc", "Liotta"), P("B4", "fandom-gtavc", "Liotta"), P("B4", "gr-vc-making-2023", "Liotta")],
          ["gtavc"]),
    claim("C13", "Vice City has nine hours of music, with more than 113 songs and commercials; the radio stations were "
          "released by Epic Records on seven albums.", "real_world_fact",
          [P("B4", "wiki-gtavc", "nine hours"), P("B4", "fandom-gtavc", "Epic")], ["gtavc"]),
    claim("C14", "Vice City was the best-selling game of 2002 in the US (NPD) and, for a time, the fastest-selling "
          "PlayStation 2 game, until San Andreas.", "real_world_fact",
          [P("B4", "npd-2002-nwr"), P("B4", "wiki-gtavc", "best-selling"), P("B4", "svg-vc-return-2023"),
           P("B4", "gr-history-2008")], ["gtavc"]),
    claim("C15", "Vice City Stories, released on PSP in October 2006, is a prequel set in Vice City in 1984.",
          "confirmed_canon",
          [P("B5", "wiki-vcs", "October 2006"), P("B5", "wiki-vcs", "1984"), P("B5", "svg-vc-return-2023"),
           P("B5", "fandom-gtavc")], ["gtavcs"], "3D", extra_sids=["S92"]),
    # ---- the long wait
    claim("C20", "Grand Theft Auto V came out on September 17, 2013.", "real_world_fact",
          [P("C1", "axios-gtav-10"), P("C1", "tnw-gtav-date")], ["gta5"]),
    claim("C21", "On February 4, 2022, Rockstar said development of the next Grand Theft Auto was well underway.",
          "real_world_fact", [P("C2", "nme-underway", "well underway"), P("C2", "nme-underway", "February 4"),
                              P("C2", "wikiwand-gta6")], ["gta6"]),
    claim("C22", "In September 2022, early development footage of the next GTA leaked; Rockstar called it a network "
          "intrusion and said work would continue as planned.", "real_world_fact",
          [P("C3", "gamedev-leak", "early development"), P("C3", "gamedev-leak", "network intrusion"),
           P("C3", "axios-leak"), P("C3", "wikiwand-gta6")], ["gta6"]),
    claim("C23", "GTA VI's first trailer was planned for December 5, 2023, leaked less than a day before, and was "
          "released early; it confirmed Vice City and a 2025 release.", "real_world_fact",
          [P("C4", "kotaku-90m", "cat was out"), P("C4", "kotaku-90m", "set in Vice City"), P("C4", "gamespot-t1", "leaked"),
           P("C4", "gamespot-t1", "Florida")], ["gta6"]),
    claim("C24", "Guinness World Records lists GTA VI Trailer 1 as the most-viewed non-music YouTube video in 24 hours, "
          "with 90,421,491 views.", "real_world_fact",
          [P("C4", "guinness-24h"), P("C4", "wikiwand-gta6")], ["gta6"]),
    claim("C25", "On May 2, 2025, GTA VI was delayed from 2025 to May 26, 2026; on November 6, 2025, it was delayed "
          "again to November 19, 2026.", "real_world_fact",
          [P("C6", "gi-delay-may26"), P("C6", "fortune-delay", "now scheduled"), P("C6", "gematsu-nov19", "delayed"),
           P("C6", "techradar-nov19")], ["gta6"]),
    claim("C26", "GTA VI launched on November 19, 2026, on PlayStation 5 and Xbox Series X|S.", "real_world_fact",
          [P("C7", "ibt-pc", "launched"), P("C7", "ggrecon-379"), P("C7", "globe-379")], ["gta6"]),
    claim("C27", "On November 20, 2026, Rockstar announced $3.79 billion in first-day retail sales and 32.5 million "
          "units sold before release.", "real_world_fact",
          [P("C8", "globe-379", "3.79"), P("C8", "globe-379", "32.5"), P("C8", "ggrecon-379", "press release"),
           O("gamedev-379", "Day-one retail sales passed a record \"$3.79 billion.\" (WebFetch summary)")], ["gta6"]),
    # ---- Leonida
    claim("C28", "Rockstar's GTA VI is set in Leonida, its version of Florida; with the second trailer in May 2025 it "
          "described six areas: Vice City, the Leonida Keys, Grassrivers, Port Gellhorn, Ambrosia and Mount Kalaga "
          "National Park.", "real_world_fact",
          [P("C5", "gi-six-areas"), P("C5", "gr-leonida", "Florida-lite"), P("C5", "wikiwand-gta6"),
           P("C4", "gamespot-t1", "Florida")], ["gta6"]),
    claim("C29", "Rockstar's descriptions: the Leonida Keys, where life 'isn't flashy but it's easy'; Port Gellhorn, "
          "'Leonida's forgotten coast'; Mount Kalaga, 'a national landmark up against the state's northern border'.",
          "real_world_fact",
          [P("C5", "gematsu-t2", "archipelago"), P("C5", "gr-leonida", "national landmark")], ["gta6"]),
    claim("C30", "Game Informer called the Leonida Keys a clear parody of the Florida Keys.", "real_world_fact",
          [P("C5", "gi-six-areas")], ["gta6"]),
    claim("C31", "GTA VI's Vice City is based on Miami; before launch, Miami New Times mapped real landmarks seen in "
          "the trailers, such as the Loews Miami Beach Hotel and the Wynwood Walls, and a fan map matched the game's "
          "Sahara Arena to Miami's Kaseya Center.", "real_world_fact",
          [P("C11", "mnt-20-landmarks"), P("C11", "gtaboom-miami"), P("C5", "gtawiki-vc-hd"),
           O("pcgamer-map", "Inspired by real-life Miami proper.")], ["gta6"]),
    claim("C32", "Rockstar's own description of the new Vice City: 'We're a long way from the '80s, but Vice City is "
          "still the sun and fun capital of America.'", "real_world_fact", [P("C5", "gematsu-t2", "long way")], ["gta6"]),
    claim("C33", "GTA VI's Vice City is a modern, 21st-century city in the HD universe: a different place from the "
          "1986 city of the 3D universe and the 1990s city of the 2D universe, not a continuation of either.",
          "interpretation",
          [P("C9", "gtawiki-vc-hd"), P("C9", "itechpost-hd", "modern continuity"), P("C9", "itechpost-hd", "1986"),
           P("C9", "gematsu-t2")], ["gta6"], "HD"),
    # ---- what carried over
    claim("C34", "Before launch, some fans compared trailer shots to the 2002 game's Ocean View Hotel, the hero's "
          "safehouse, and believed a background mansion was his; other fans called that grasping at straws.",
          "fan_theory", [P("C10", "gr-21years"), P("C10", "dexerto-t2-eggs")], ["gta6"], "HD", spoiler="none"),
    claim("C35", "Kotaku's comparison screenshots set a rundown trailer park against its 2002 counterpart, and noted how "
          "much more crowded and alive GTA VI's dance clubs look than Vice City's smaller Malibu Club.", "real_world_fact",
          [O("kotaku-26", "In both screenshots, Rockstar is trying to recreate a rundown trailer park in the middle of Florida."),
           O("kotaku-26", "how much more crowded and alive the dance clubs in GTA 6 look compared to the smaller Malibu "
                          "Club in GTA Vice City.")], ["gta6"]),
    claim("C36", "On November 24, 2026, Gizmodo, 80.lv and DLCompare reported a hidden GTA VI sequence found by a player "
          "called Memeio: spelling the Vice City cheat 'Life is passing me by' by visiting 12 substations of the power "
          "company LPL opens a pink portal at the LPL power station, leading to a PS2-era Vice City with Kent Paul, "
          "voiced by original actor Danny Dyer, and rewards of Tommy Vercetti's Hawaiian shirt and motorcycle. The "
          "reports carry no confirmation from Rockstar.", "real_world_fact",
          [P("C10", "gizmodo-portal"),
           O("gizmodo-portal", "A player named Memeio, who tweeted about it ... The page doesn't say Rockstar confirmed "
                               "or commented. (WebFetch summary, Nov 24, 2026)"),
           P("C10", "80lv-portal", "PS2-era"), P("C10", "80lv-portal", "Hawaiian"), P("C10", "dlcompare-portal")],
          ["gta6"], spoiler="minor"),
]


def carry_over():
    """Tommy's arrival (minor spoilers only) from episode 2's dossier, with its sources and evidence."""
    d2 = json.load(open(os.path.join(EP2, "research.json")))
    keep = {"C118", "C119", "C120"}
    claims = [c for c in d2["claims"] if c["id"] in keep]
    need = {s for c in claims for s in c["source_ids"]}
    sources = [s for s in d2["sources"] if s["id"] in need]
    return claims, sources


# ---------------------------------------------------------------- visual helpers (same house style as episode 2)
def ill(p, id, motion=None):
    v = {"kind": "illustration", "prompt": p, "id": id}
    if motion:
        v["motion"] = motion
    return v


def reuse(of, motion): return {"kind": "reuse", "of": of, "motion": motion}


def card(style, heading="", lines=(), rows=(), motion="none", **kw):
    v = {"kind": "text_card", "style": style, "heading": heading, "lines": list(lines), "rows": [list(r) for r in rows],
         "motion": motion}
    v.update(kw)
    return v


def frame(tag, sub, image, look, motion):
    return dict(card("frame", tag, [sub], motion=motion), bg_of=image, look=look)


CARD = {"kind": "chapter_card"}

# Rule for this episode: places and objects only. No people's faces, no protagonists, no signature outfits, no logos,
# no readable text. Three cities, three looks: the 1997 city is flat and seen from above, the 1986 city is neon, the
# modern city is bright daylight and phone-screen glare.
OLD = "Seen from directly overhead like a 1990s top-down map, flat bright colours, simple blocky shapes"
NEON = "Fictional 1986 subtropical coastal city, pastel art-deco hotels, palm silhouettes, pink and teal neon with no letters"
MODERN = "Fictional present-day subtropical coastal city, glass towers, palm-lined causeways, hard bright sunlight"

C = []  # chapters: (id, title, purpose, target_words, segments); segment = (narration, claim_ids, visuals[, extra])

C.append(("ch01", "One Name, Three Cities", "Cold open (experiment: 20-25 s, straight into the story).", 55, [
    ("Vice City has been built three times.", ["C03", "C08", "C28"],
     [ill("Atmospheric, non-graphic. Three postcards of the same fictional subtropical coastal city pinned side by side on "
          "a sun-faded corkboard: one a flat overhead map in blocky bright colours, one a pink and teal neon skyline at "
          "night, one a modern glass skyline in hard daylight. No people, no readable text.", "img_postcards", "zoom_in")]),
    ("First in 1997, seen from straight above. Then in 2002, as a neon 1986. And on November 19th, 2026, as the "
     "heart of GTA VI.", ["C01", "C08", "C26"],
     [ill(f"Bright, non-graphic. {OLD}: a small coastal city grid with beaches, a bay, a few bridges and tiny cars. No "
          "people, no text.", "img_grid", "zoom_out"),
      ill(f"Atmospheric, non-graphic. {NEON}, a beach boulevard at dusk, a vintage convertible parked under a glowing "
          "hotel sign with no letters. No people.", "img_neon_strip", "pan_right"),
      ill(f"Bright, non-graphic. {MODERN}, aerial view of a long causeway into a skyline, boats in turquoise water, "
          "midday glare. No people, no logos.", "img_causeway", "zoom_in")]),
    ("Same name. Three separate universes. No GTA VI story spoilers, just the city. Here's how one fake Miami became "
     "three different places.", ["C05", "C33"],
     [dict(card("worlds", "ONE NAME, THREE CITIES", reveal=True, cues=["Three", "spoilers", "Miami"]),
           panels=[{"title": "1997", "sub": "2D universe", "image": "img_grid", "look": "handheld", "focus": True},
                   {"title": "1986", "sub": "3D universe", "image": "img_neon_strip", "look": "vice_city", "focus": True},
                   {"title": "TODAY", "sub": "HD universe", "image": "img_causeway", "look": "hd_universe", "focus": True,
                    "badge": "NO STORY SPOILERS"}])],
     {"pause_after": 0.6}),
]))

C.append(("ch02", "The First Vice City", "1997: the top-down original in the 2D universe.", 140, [
    ("It starts with a cops-and-robbers idea at a studio called DMA Design. The working name was Race'n'Chase.",
     ["C02"],
     [CARD, ill("Nostalgic, non-graphic. A cluttered mid-1990s game studio desk at night: a chunky beige computer monitor "
                "showing a tiny overhead city, floppy disks, graph paper covered in hand-drawn street plans, a cold mug. "
                "No people, no logos, no readable text.", "img_studio")]),
    ("In late 1997 it shipped as Grand Theft Auto, published by BMG Interactive, with the camera looking straight "
     "down on the streets.", ["C01"],
     [ill(f"Bright, non-graphic. {OLD}: a crossroads with tiny cars and a small police car with flashing lights, palm "
          "trees as green dots. No people, no text.", "img_topdown_cars", "zoom_in")]),
    ("It had three cities. Liberty City was its New York, San Andreas its San Francisco, and the third, Vice City, its "
     "Miami.", ["C03"],
     [dict(card("worlds", "GRAND THEFT AUTO, 1997", reveal=True, cues=["New", "San", "Vice"]),
           panels=[{"title": "LIBERTY CITY", "sub": "New York", "image": "img_ny_overhead", "look": "handheld"},
                   {"title": "SAN ANDREAS", "sub": "San Francisco", "image": "img_sf_overhead", "look": "handheld"},
                   {"title": "VICE CITY", "sub": "Miami", "image": "img_grid", "look": "handheld", "focus": True}]),
      {**ill(f"Bright, non-graphic. {OLD}: a dense grid of grey city blocks on an island between two rivers, an elevated "
             "railway line, tiny yellow cars. No people, no text.", "img_ny_overhead"), "show": False},
      {**ill(f"Bright, non-graphic. {OLD}: steep hilly streets running down to a bay, a long suspension bridge, tiny "
             "cable cars. No people, no text.", "img_sf_overhead"), "show": False}]),
    ("This first Vice City was a flat grid of streets, with districts named Vice Beach, Felicity, Little Dominica "
     "and Little Bogota.", ["C04"],
     [ill(f"Bright, non-graphic. {OLD}: a beachfront strip of tiny hotels and a long sandy beach, a marina with little "
          "boats, turquoise water. No people, no text.", "img_vice_beach_old", "pan_left")]),
    ("Fans now file it under the 2D universe. In a 2011 fan Q&A, Rockstar described its universes as its worlds "
     "interpreted at different definitions: 2D, 3D and high definition.", ["C05"],
     [reuse("img_grid", "zoom_to:0.5,0.5,0.45"),
      dict(card("rows", "THE 2D UNIVERSE", rows=[["CITY", "Vice City"], ["GAME", "Grand Theft Auto, 1997"],
                                                 ["MODELLED ON", "Miami"]]), bg_of="img_vice_beach_old", look="handheld")]),
    ("Five years later, the city came back. This time, you could look up.", [],
     [reuse("img_neon_strip", "zoom_out")], {"pause_after": 0.5}),
]))

C.append(("ch03", "The Neon City", "1986: the 2002 game and its 1984 prequel in the 3D universe.", 240, [
    ("Grand Theft Auto: Vice City came out on PlayStation 2 in October 2002, made by Rockstar North.", ["C07"],
     [CARD, reuse("img_neon_strip", "zoom_in")]),
    ("It was meant to be a smaller add-on, about a year of work, and grew into a full game. Technical director Obbe "
     "Vermeij later called that year probably the most stressful he had at Rockstar.", ["C09"],
     [ill("Tense, non-graphic. An early-2000s open-plan game studio late at night: rows of bulky monitors glowing with "
          "a pastel city under construction, a wall calendar with every day crossed off, takeaway boxes. No people, "
          "no logos, no readable text.", "img_crunch", "zoom_in")]),
    ("It's set in 1986, in a city based heavily on Miami, and the team made research trips there after finishing GTA "
     "III.", ["C08", "C10"],
     [ill(f"Warm, non-graphic. {NEON}: an ocean-side boulevard at golden hour, a row of pastel hotels with curved "
          "balconies, roller-skate tracks in the sand. No people, no readable signs.", "img_ocean_drive", "pan_right"),
      ill("Nostalgic, non-graphic. A research-trip table in a hotel room: instant photos of pastel hotels and palm trees, "
          "a fold-out city map with circled streets, a disposable camera. No people, no readable text.",
          "img_research_trip")]),
    ("The influences are easy to spot. The film Scarface and the TV series Miami Vice both shaped it.", ["C11"],
     [ill(f"Cinematic, non-graphic. {NEON}: a fast white powerboat cutting across a bay at night toward a lit skyline, "
          "spray glowing pink. No people visible, no logos.", "img_powerboat", "pan_left")]),
    ("Ray Liotta voiced the lead, Tommy Vercetti, who spent fifteen years in prison before 1986.", ["C12", "C118"],
     [ill("Moody, non-graphic. A 1980s prison release room: a cardboard box of personal belongings on a counter, a "
          "folded suit, an old wristwatch, a release form with no readable text. No people.", "img_release", "zoom_in")]),
    ("His old crime family sends him south to oversee a drug deal and grow their business. The deal is ambushed, and "
     "the money and the drugs are gone.", ["C119", "C120"],
     [ill("Tense, non-graphic. Night at a fictional 1980s harbour dock: an open, empty briefcase on wet boards, banknotes "
          "blowing away in the wind, distant flashing lights across the water. No people.", "img_empty_case", "zoom_in")]),
    ("What happens next is the story most players remember. Our first documentary told its darker side, so here, "
     "let's stay with the city.", [],
     [reuse("img_ocean_drive", "zoom_to:0.3,0.4,0.5")]),
    ("And the city was loud. Over nine hours of music, more than a hundred and thirteen songs and commercials, later "
     "released by Epic Records on seven albums.", ["C13"],
     [ill("Nostalgic, non-graphic. A 1980s car dashboard at night with a glowing radio dial, a stack of cassette tapes "
          "on the passenger seat, neon reflections on the windscreen. No logos, no readable text.", "img_radio", "zoom_in"),
      ill("Colourful, non-graphic. Seven vinyl record sleeves fanned out on a pastel bedspread, each a different neon "
          "colour with abstract palm and sunset shapes, no text or logos.", "img_records")]),
    ("It was the best-selling game of 2002 in the United States, and for a while the fastest-selling PlayStation 2 "
     "game ever, until San Andreas beat it.", ["C14"],
     [ill("Celebratory, non-graphic. A 2002 game shop window at night lined with identical anonymous game boxes in pink "
          "and teal, a hand-drawn 'sold out' style sign shape with no readable text, a queue line marked on the floor. "
          "No people, no logos.", "img_shop_window", "pan_right")]),
    ("In 2006, Vice City Stories went back two years, to 1984, in the same city.", ["C15"],
     [ill(f"Calm, non-graphic. {NEON}, an earlier, quieter version of the same skyline at dawn with fewer towers and "
          "construction cranes on the waterfront. No people.", "img_1984_dawn", "zoom_out")]),
    ("Together, 1984 and 1986 are the Vice City most people mean when they say the name.", ["C15", "C08"],
     [dict(card("timeline", "VICE CITY, THREE TIMES", reveal=True, cues=["1984", "1986"]), id="v_vc_years",
           events=[{"year": 1984, "label": "VICE CITY", "sub": "Vice City Stories", "look": "vice_city"},
                   {"year": 1986, "label": "VICE CITY", "sub": "Vice City (2002)", "look": "vice_city"}],
           reveal_from_empty=True, bg_of="img_1984_dawn", look="vice_city")], {"pause_after": 0.5}),
]))

C.append(("ch04", "Separate Universes", "Why the three cities are not the same place.", 115, [
    ("Here's the part that trips people up. In 2008, GTA IV started what fans call the HD universe.", ["C06"],
     [CARD, ill("Atmospheric, non-graphic. Three glass snow-globe-like domes on a dark table, each holding a tiny "
                "different city: a flat blocky one, a neon one, a modern glass one, lit from above. No people, no text.",
                "img_domes", "zoom_in")]),
    ("These worlds share city names and car names. Otherwise, they're independent of one another.", ["C06"],
     [reuse("img_domes", "pan_right")]),
    ("Rockstar has said as much. In that same 2011 Q&A, it said it didn't believe any GTA III characters could exist in "
     "the GTA IV universe.", ["C05"],
     [ill("Moody, non-graphic. A single empty chair under a spotlight on one side of a closed glass wall, a different "
          "modern city skyline visible through the glass beyond. No people, no text.", "img_glass_wall", "zoom_in")]),
    ("So the 1997 city, the 1986 city and the modern one aren't one place growing older. They're three cities that "
     "share a name.", ["C33", "C05"],
     [dict(card("worlds", "THREE UNIVERSES", reveal=True, cues=["1997", "1986", "modern"]),
           panels=[{"title": "2D", "sub": "Vice City, 1997", "image": "img_grid", "look": "handheld"},
                   {"title": "3D", "sub": "Vice City, 1984-1986", "image": "img_ocean_drive", "look": "vice_city"},
                   {"title": "HD", "sub": "Vice City, today", "image": "img_causeway", "look": "hd_universe",
                    "focus": True}])]),
    ("Rockstar's own description of the new one says it plainly: we're a long way from the eighties, but Vice City is "
     "still the sun and fun capital of America.", ["C32"],
     [reuse("img_causeway", "zoom_to:0.6,0.4,0.5")], {"pause_after": 0.5}),
]))

C.append(("ch05", "The Long Wait", "2013 to 2026: how the third Vice City arrived.", 165, [
    ("GTA V came out on September 17th, 2013.", ["C20"],
     [CARD, ill("Quiet, non-graphic. A wall calendar from 2013 with one September date circled in marker, pinned in a "
                "sunlit room, dust in the light. No people, no readable text other than shapes.", "img_calendar",
                "zoom_in")]),
    ("Rockstar didn't confirm the next game until February 4th, 2022, when it said development was well underway.",
     ["C21"],
     [ill("Hopeful, non-graphic. A phone lying on a bedside table at night, its screen lit with an unreadable "
          "notification, a stack of old game cases beside it. No people, no logos, no readable text.", "img_phone",
          "zoom_in")]),
    ("That September, early development footage leaked. Rockstar called it a network intrusion, and said work would "
     "continue as planned.", ["C22"],
     [ill("Tense, non-graphic. A dark server room with one rack's lights flashing red, a cracked open laptop on the "
          "floor glowing with blurry video thumbnails. No people, no readable text.", "img_server", "pan_left")]),
    ("The first trailer was planned for December 5th, 2023. It leaked less than a day before, so Rockstar put it out "
     "early. It confirmed Vice City, and a 2025 release.", ["C23"],
     [ill(f"Exciting, non-graphic. A dark living room lit only by a big TV showing a blurred {MODERN.lower()} at "
          "sunset, a game controller on the sofa. No people, no logos, no readable text.", "img_tv_trailer", "zoom_in")]),
    ("Guinness World Records lists it as the most-viewed non-music YouTube video in its first 24 hours: about 90.4 "
     "million views.", ["C24"],
     [dict(card("rows", "TRAILER 1", rows=[["PLANNED", "5 December 2023"], ["FIRST 24 HOURS", "90.4 million views"],
                                         ["RECORD", "Most-viewed non-music video"]]), bg_of="img_tv_trailer",
           look="hd_universe")]),
    ("Then the waiting got longer. In May 2025, the game moved to May 26th, 2026. That November, it moved again, to "
     "November 19th, 2026.", ["C25"],
     [reuse("img_calendar", "zoom_to:0.4,0.5,0.45"),
      dict(card("timeline", "THE LONG WAIT", reveal=True, cues=["2013", "2022", "2023", "May", "November", "19th"]),
           id="v_wait", reveal_from_empty=True,
           events=[{"year": 2013, "label": "GTA V", "sub": "Sept 17", "look": "neutral"},
                   {"year": 2022, "label": "CONFIRMED", "sub": "Feb 4", "look": "neutral"},
                   {"year": 2023, "label": "TRAILER 1", "sub": "Dec 5", "look": "hd_universe"},
                   {"year": 2025, "label": "DELAYED", "sub": "to May 26, 2026", "look": "neutral"},
                   {"year": 2025, "label": "DELAYED", "sub": "to Nov 19, 2026", "look": "neutral"},
                   {"year": 2026, "label": "LAUNCH", "sub": "Nov 19", "look": "hd_universe"}])]),
    ("This time the date held. On November 19th, 2026, GTA VI launched on PlayStation 5 and Xbox Series X and S.",
     ["C26"],
     [ill("Celebratory, non-graphic. A midnight launch outside a shop on a warm night, a long empty queue barrier, "
          "confetti on the pavement, the shop window glowing pink and teal. No people, no logos, no readable text.",
          "img_midnight", "pan_right")]),
    ("The next day, Rockstar announced 3.79 billion dollars in first-day retail sales, and 32.5 million units sold "
     "before release.", ["C27"],
     [dict(card("rows", "LAUNCH", rows=[["FIRST DAY", "$3.79 billion in retail sales"],
                                       ["BEFORE RELEASE", "32.5 million units"], ["SOURCE", "Rockstar, 20 Nov 2026"]]),
           bg_of="img_midnight", look="hd_universe")], {"pause_after": 0.5}),
]))

C.append(("ch06", "Leonida's Vice City", "The third city: setting only, from Rockstar's own descriptions.", 140, [
    ("The new Vice City sits in Leonida, Rockstar's version of Florida.", ["C28"],
     [CARD, reuse("img_causeway", "zoom_out")]),
    ("Alongside the second trailer, in May 2025, Rockstar described six areas: Vice City, the Leonida Keys, "
     "Grassrivers, Port Gellhorn, Ambrosia and Mount Kalaga National Park.", ["C28"],
     [dict(card("map", "LEONIDA", reveal=True, cues=["Vice", "Keys", "Grassrivers", "Gellhorn", "Ambrosia", "Kalaga"]),
           id="v_leonida", outline="usa",
           markers=[{"label": "VICE CITY", "lonlat": [-80.2, 25.8], "look": "hd_universe"},
                    {"label": "LEONIDA KEYS", "lonlat": [-81.3, 24.7], "look": "hd_universe", "side": "left"},
                    {"label": "GRASSRIVERS", "lonlat": [-81.0, 26.0], "look": "hd_universe", "side": "left"},
                    {"label": "PORT GELLHORN", "lonlat": [-85.6, 30.2], "look": "hd_universe", "side": "left"},
                    {"label": "AMBROSIA", "lonlat": [-82.0, 28.0], "look": "hd_universe", "side": "left"},
                    {"label": "MOUNT KALAGA", "lonlat": [-84.0, 30.6], "look": "hd_universe"}],
           tags=["SETTING ONLY · NO STORY SPOILERS", "PLACEMENT ILLUSTRATIVE"])]),
    ("The descriptions read like travel brochures. The Keys, where life isn't flashy but it's easy. Port Gellhorn, "
     "Leonida's forgotten coast. Mount Kalaga, a national landmark up against the state's northern border.", ["C29"],
     [ill("Relaxed, non-graphic. A small tropical island chain at sunset seen from a low bridge, mangroves, a lone "
          "fishing boat, warm orange light. No people, no logos.", "img_keys", "pan_right"),
      ill("Melancholy, non-graphic. A faded small coastal town on an overcast day: shuttered motels, an empty pier, "
          "rusting beach rides. No people, no readable signs.", "img_forgotten_coast", "pan_left"),
      ill("Peaceful, non-graphic. A forested hill country at dawn with mist in the valleys, an off-road trail and a "
          "wooden ranger lookout. No people.", "img_kalaga", "zoom_out")]),
    ("Game Informer called the Keys a clear parody of the Florida Keys.", ["C30"],
     [reuse("img_keys", "zoom_to:0.5,0.5,0.5")]),
    ("And Vice City is again Rockstar's Miami. Before launch, Miami New Times mapped real landmarks spotted in the "
     "trailers, from the Loews Miami Beach Hotel to the Wynwood Walls.", ["C31"],
     [ill(f"Vibrant, non-graphic. {MODERN}: a street of warehouses covered in huge abstract colourful murals with no "
          "letters or faces, palm trees, afternoon light. No people, no logos.", "img_murals", "pan_right"),
      ill(f"Bright, non-graphic. {MODERN}: a curved white beachfront hotel tower above a busy beach, a small plane "
          "towing a blank banner across the sky. No people visible up close, no readable text.", "img_beach_hotel",
          "zoom_in")]),
    ("Fan mappers matched its Sahara Arena to Miami's Kaseya Center.", ["C31"],
     [ill(f"Bright, non-graphic. {MODERN}: a large modern arena on the waterfront at dusk with a curved roof, cruise ship "
          "in the bay behind. No logos, no readable text, no people.", "img_arena", "zoom_out")]),
    ("Where the 2002 game was a period piece, this is a modern, 21st-century city.", ["C33"],
     [dict(card("compare", "SAME NAME", motion="none", reveal=True, cues=["21st-century"]),
           left={"label": "1986", "sub": "3D universe", "image": "img_ocean_drive", "look": "vice_city"},
           right={"label": "TODAY", "sub": "HD universe", "image": "img_beach_hotel", "look": "hd_universe"})],
     {"pause_after": 0.5}),
]))

C.append(("ch07", "What Carried Over", "Nods to the old city: fan sightings, comparisons and a reported secret.", 175, [
    ("So did anything make it across? Before launch, some fans held trailer shots up against the 2002 game.",
     ["C34"],
     [CARD, ill("Curious, non-graphic. Two printed photos held side by side over a desk, one of a pastel 1980s beach "
                "hotel at night, one of a modern beach hotel in daylight, a magnifying glass between them. No people's "
                "faces, no readable text.", "img_side_by_side", "zoom_in")]),
    ("They pointed to a beachfront hotel like the Ocean View, the hero's safehouse, and a mansion some fans "
     "believed was his. Other fans called that grasping at straws.", ["C34"],
     [reuse("img_ocean_drive", "zoom_to:0.7,0.55,0.5"),
      ill("Mysterious, non-graphic. A grand white waterfront mansion on a private island at dusk, seen from far across "
          "the water through a telephoto haze. No people.", "img_far_mansion", "zoom_in")]),
    ("Kotaku lined up screenshots too: a rundown trailer park in both games, and dance clubs far more crowded and "
     "alive than the old Malibu Club.", ["C35"],
     [ill("Nostalgic, non-graphic. A rundown Florida trailer park under a heavy afternoon sky, plastic flamingos, a "
          "satellite dish, an old pickup. No people, no readable signs.", "img_trailer_park", "pan_left"),
      ill("Energetic, non-graphic. An empty modern nightclub dance floor lit by pink and teal lasers, haze, a DJ booth "
          "with no one in it. No people, no logos.", "img_club", "zoom_in")]),
    ("Then, five days after launch, came the strangest report.", ["C36"],
     [ill(f"Eerie, non-graphic. {MODERN.split(',')[0]} at night: a fenced electrical power station humming with light, "
          "cables overhead, a faint pink glow between two transformers. No people, no logos, no readable text.",
          "img_power_station", "zoom_in")]),
    ("On November 24th, Gizmodo, 80.lv and DLCompare reported a player's find: spell out an old Vice City cheat, life "
     "is passing me by, by visiting twelve substations of the power company LPL, and a pink portal opens at its "
     "power station.", ["C36"],
     [dict(card("rows", "REPORTED, NOT CONFIRMED", rows=[["FOUND BY", "a player, Memeio"],
                                                          ["THE KEY", "an old cheat, spelled across 12 substations"],
                                                          ["REPORTED", "24 November 2026"]]),
           bg_of="img_power_station", look="hd_universe"),
      ill("Eerie, non-graphic. A glowing pink circular portal hanging in the air inside a fenced power station yard at "
          "night, sparks of light drifting, chain-link fence in the foreground. No people.", "img_portal", "zoom_in")]),
    ("Through it, those reports say, is a PS2-era Vice City, an old face, Kent Paul, voiced by original actor Danny "
     "Dyer, and Tommy's Hawaiian shirt and motorcycle as rewards.", ["C36"],
     [ill(f"Nostalgic, non-graphic. {NEON}, rendered in chunky low-polygon early-2000s style with blurry textures, a "
          "patterned short-sleeved shirt folded on the seat of a parked motorcycle. No people.", "img_lowpoly",
          "zoom_out")]),
    ("Rockstar hasn't confirmed it in any of those reports. If it's real, it's a door between universes that, "
     "officially, don't touch.", ["C36", "C05"],
     [dict(card("compare", "A DOOR BETWEEN WORLDS", motion="none", reveal=True, cues=["door"]),
           left={"label": "2002", "sub": "3D universe", "image": "img_lowpoly", "look": "vice_city"},
           right={"label": "2026", "sub": "HD universe", "image": "img_portal", "look": "hd_universe"})],
     {"pause_after": 0.6}),
]))

C.append(("ch08", "Same Name, Different City", "Conclusion and the comment question.", 105, [
    ("Three Vice Cities. A 1997 grid seen from above. A neon 1986 shaped by Scarface and Miami Vice. And a modern "
     "city that's a long way from the eighties.", ["C03", "C08", "C11", "C32"],
     [CARD, reuse("img_postcards", "zoom_out")]),
    ("None of them is the same place; Rockstar treats them as separate universes. What survives is the idea: a "
     "sunburnt parody of Miami, rebuilt for whatever a game could be at the time.", ["C05", "C33"],
     [dict(card("worlds", "EVERY VICE CITY", reveal=False),
           panels=[{"title": "1997", "sub": "2D universe", "image": "img_grid", "look": "handheld", "focus": True},
                   {"title": "1986", "sub": "3D universe", "image": "img_ocean_drive", "look": "vice_city", "focus": True},
                   {"title": "TODAY", "sub": "HD universe", "image": "img_causeway", "look": "hd_universe",
                    "focus": True}]),
      reuse("img_domes", "zoom_out")]),
    ("So, which Vice City did you grow up with?", [],
     [reuse("img_neon_strip", "zoom_to:0.5,0.4,0.4")]),
    ("And does the new one feel like the same city? Tell me in the comments.", [],
     [reuse("img_causeway", "zoom_in")]),
    ("If you want the 1986 city's darker history, that documentary is on the channel.", [],
     [reuse("img_ocean_drive", "zoom_out")], {"pause_after": 3.0}),
]))

SPEECH_WPS = 167 / 60   # measured speaking pace at 0.9 in the episode 1 production run
MAX_HOLD = 7.5          # house pacing rule: seconds on one shot before it moves on
REFRAMES = ["zoom_to:0.3,0.4,0.5", "pan_left", "zoom_to:0.7,0.55,0.5", "zoom_out", "zoom_to:0.5,0.3,0.45", "pan_right"]


def engagement_pass(chs):
    """Same free pass as episodes 1-2: a long line gets a second, reframed shot of its own image (never a paid image)."""
    k = 0
    for cid, _, _, _, segs in chs:
        for sg in segs:
            visuals = sg[2]
            if len(sg) > 3 and sg[3].get("pause_after", 0) >= 3:
                continue
            secs = len(sg[0].split()) / SPEECH_WPS + (sg[3].get("pause_after", 0.45) if len(sg) > 3 else 0.45)

            def shots():
                n = 0
                for v in visuals:
                    if v.get("show") is False or v.get("kind") == "slot":
                        continue
                    n += len(graphics.steps(v)) if v.get("reveal") and v.get("style") in graphics.STYLES else 1
                return n
            while secs / max(shots(), 1) > MAX_HOLD:
                src = next((v for v in reversed(visuals) if v.get("kind") in ("illustration", "reuse")
                            and v.get("show") is not False), None)
                bg = next((v.get("bg_of") for v in reversed(visuals) if v.get("bg_of")), None)
                if src is None and bg is None:
                    break
                of = (src["of"] if src.get("kind") == "reuse" else src["id"]) if src else bg
                visuals.append(reuse(of, REFRAMES[k % len(REFRAMES)]))
                k += 1


engagement_pass(C)


def dossier():
    carried, carried_sources = carry_over()
    return {"topic": "Every Vice City: 1997, 1986 and GTA VI",
            "scope": "The three cities named Vice City: the 2D universe original (GTA, 1997), the 3D universe city of "
                     "Vice City (2002, set 1986) and Vice City Stories (1984), and GTA VI's modern HD universe city. "
                     "GTA VI: setting, real-world history and reported Easter eggs only; no GTA VI story content.",
            "research_status": "Research pass by Claude (agent) on 2026-12-08 from pages fetched or search results read "
                               "in that session (notes: draft/research_A.json, draft/research_C.json). Tommy's arrival "
                               "claims carried over from episode 2 with their evidence. Nothing checked in-game or by a "
                               "human. Wikipedia could not be fetched directly for some pages; a Wikiwand mirror was used.",
            "thesis": "One name, three cities in three separate universes: what carries over is the idea of Vice City, "
                      "not the place.",
            "sources": SOURCES + carried_sources, "claims": CLAIMS + carried,
            "open_questions": [
                "C36 (the reported portal Easter egg): three outlets on one day, all from one player's find; no Rockstar "
                "confirmation. Narrated as reported, not confirmed. A human check in the game would upgrade it."]}


def build():
    prod = load_production(os.path.join(EP, "production.json"))
    dos = dossier()
    rep = validate_dossier(dos, prod)
    outline = {"title": prod["title"], "chapters": [
        {"id": cid, "title": t, "purpose": p, "target_words": tw,
         "claim_ids": sorted({c for seg in segs for c in seg[1]}, key=lambda x: int(x[1:]))}
        for cid, t, p, tw, segs in C]}
    chapters, results, earlier = [], [], []
    for (cid, t, p, tw, segs), och in zip(C, outline["chapters"]):
        ch = {"chapter_id": cid, "summary": p,
              "segments": [{"narration": sg[0], "claim_ids": sg[1], "visuals": sg[2], **(sg[3] if len(sg) > 3 else {})}
                           for sg in segs]}
        r = validate_chapter(ch, och, dos, earlier)
        results.append({"chapter": cid, **r})
        earlier.append(ch)
        chapters.append(ch)
    orep = validate_outline(outline, dos, word_budget(prod["target_minutes"]))
    deps = outline_dependencies(outline, rep["readiness"])
    return prod, dos, rep, outline, chapters, results, orep, deps


if __name__ == "__main__":
    prod, dos, rep, outline, chapters, results, orep, deps = build()
    print("dossier:", rep["passed"], rep.get("readiness_counts"), "escalate:", rep.get("escalate"))
    for e in rep.get("errors", [])[:20]:
        print("  dossier error:", e)
    print("outline:", orep["passed"], orep["errors"][:5], orep["warnings"][:5])
    for r in results:
        print(r["chapter"], r["words"], "OK" if r["passed"] else r["errors"], r["warnings"][:3])
    print("omit:", [o for d in deps for o in d["omit"]])
    words = sum(r["words"] for r in results)
    print("total words", words, "~min at 167 wpm:", round(words / 167, 1))
    ok = rep["passed"] and not rep["escalate"] and orep["passed"] and all(r["passed"] for r in results)
    json.dump(dos, open(os.path.join(EP, "research.json"), "w"), indent=2, ensure_ascii=False)
    if ok:
        script = assemble_script(prod, {"chapters": outline["chapters"]}, chapters)
        script["status"] = "Agent draft 2026-12-08; approvals recorded only when every free check passes"
        json.dump(script, open(os.path.join(EP, "script.json"), "w"), indent=2, ensure_ascii=False)
        json.dump({"status": "Agent outline 2026-12-08", "chapters": outline["chapters"]},
                  open(os.path.join(EP, "outline.json"), "w"), indent=2, ensure_ascii=False)
        with open(os.path.join(EP, "SOURCES.md"), "w") as f:
            f.write(sources_markdown(prod, script, dos))
        print(len(script["scenes"]), "scenes written")
    else:
        print("NOT written: a check failed")
    sys.exit(0 if ok else 1)
