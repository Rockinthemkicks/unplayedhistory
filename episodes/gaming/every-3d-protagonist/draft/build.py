"""Episode 2 builder: "Every 3D-Era GTA Protagonist: How They Rose & What Happened After".
Writes research.json, outline.json and script.json for the production (offline, free).
Vic and Tommy claims are carried over from the episode 1 dossier with their sources and evidence.
Run from the repo root: python3 episodes/gaming/every-3d-protagonist/draft/build.py"""
import json, os, sys
sys.path.insert(0, os.getcwd())
from modules.gaming.config import load_production
from modules.gaming import graphics
from modules.gaming.research import validate_dossier
from modules.gaming.script_engine import (validate_chapter, validate_outline, outline_dependencies, word_budget,
                                          assemble_script)

HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.dirname(HERE)
EP1 = os.path.join(os.path.dirname(EP), "vice-city-dark-history")
TODAY = "2026-12-01"


def ill(p, id=None, motion=None):
    v = {"kind": "illustration", "prompt": p}
    if id: v["id"] = id
    if motion: v["motion"] = motion
    return v


def reuse(of, motion): return {"kind": "reuse", "of": of, "motion": motion}


def card(style, heading="", lines=(), rows=(), note=None, motion="none", **kw):
    v = {"kind": "text_card", "style": style, "heading": heading, "lines": list(lines), "rows": [list(r) for r in rows],
         "motion": motion}
    if note: v["note"] = note
    v.update(kw)
    return v


def case_file(name, game, year, city, started, bg):
    """The recurring 'case file' card that opens each protagonist's chapter."""
    return dict(card("rows", name, rows=[["GAME", game], ["SET IN", f"{year}, {city}"], ["STARTED AS", started]]),
                bg_of=bg)


def outcome(text, bg):
    return dict(card("stamp", text, [""]), bg_of=bg)


CARD = {"kind": "chapter_card"}


# ---------------------------------------------------------------- motion graphics (render review 2026-12-01)
def hide(v):
    """Keeps a paid illustration's definition in place (images are cached by prompt and order) without showing it."""
    return dict(v, show=False)


def frame(tag, sub, image, look, motion):
    """A montage shot: one world's picture in its own look, with a location/year tag."""
    return dict(card("frame", tag, [sub], motion=motion), bg_of=image, look=look)


PEOPLE = [  # ring order: each connected pair sits side by side and no line crosses a name
    {"id": "vic", "label": "VIC", "name": "VICTOR VANCE", "sub": "Vice City Stories · 1984", "year": "1984",
     "look": "vice_city", "image": "img_base", "art": "art_vic", "initials": "VV"},
    {"id": "tommy", "label": "TOMMY", "name": "TOMMY VERCETTI", "sub": "Vice City · 1986", "year": "1986",
     "look": "vice_city", "image": "img_mansion", "art": "art_tommy", "initials": "TV"},
    {"id": "mike", "label": "MIKE", "name": "MIKE", "sub": "GTA Advance · 2000", "year": "2000",
     "look": "handheld", "image": "img_topdown", "art": "art_mike", "initials": "M"},
    {"id": "cj", "label": "CJ", "name": "CARL JOHNSON", "sub": "San Andreas · 1992", "year": "1992",
     "look": "san_andreas", "image": "img_culdesac", "art": "art_cj", "initials": "CJ"},
    {"id": "claude", "label": "CLAUDE", "name": "CLAUDE", "sub": "GTA III · 2001", "year": "2001",
     "look": "liberty_city", "image": "img_alley", "art": "art_claude", "initials": "C"},
    {"id": "toni", "label": "TONI", "name": "TONI CIPRIANI", "sub": "Liberty City Stories · 1998", "year": "1998",
     "look": "liberty_city", "image": "img_pier", "art": "art_toni", "initials": "TC"},
]
LINKS = [{"from": "vic", "to": "tommy", "label": "dies in his opening scene"},
         {"from": "cj", "to": "claude", "label": "wins his garage, loses Catalina to him"},
         {"from": "toni", "to": "claude", "label": "gives him jobs; he kills Toni's boss"},
         {"from": "mike", "to": "claude", "label": "8-Ball: ally to both"}]


def web(n, cues=(), heading="SIX LIVES, ONE WORLD", bg=None, look=None):
    nodes = [{"id": p["id"], "label": p["label"], "sub": p["year"], "look": p["look"], "art": p["art"],
              "initials": p["initials"]} for p in PEOPLE]
    v = dict(card("web", heading, motion="none", reveal=bool(cues)), nodes=nodes, edges=LINKS[:n], banner=bool(cues))
    if cues:
        v.update(cues=list(cues), reveal_start=n - len(cues))
    if bg:
        v.update(bg_of=bg, look=look)
    return v


def tiles(heading, reveal=False, tags=None, look=None):
    t = [{"name": p["name"], "sub": p["sub"], "look": p["look"], "image": p["image"], "art": p["art"],
          **({"tag": tags[i]} if tags else {})} for i, p in enumerate(PEOPLE_STORY)]
    return dict(card("tiles", heading, motion="none", reveal=reveal), tiles=t)


PEOPLE_STORY = sorted(PEOPLE, key=lambda p: p["year"])   # tiles read in story order

# ---------------------------------------------------------------- gameplay footage slots (review 2026-12-01)
# Footage is used only when a clip has been registered in assets/provenance.json with its source and rights
# (draft/register_footage.py). Nothing is downloaded by this pipeline. With no clip registered, the slot is
# dropped and the illustration beside it carries the shot. Clips are trimmed to the line they illustrate, so no
# cutscene plays uninterrupted for long (MAX_CLIP_SECONDS).
MAX_CLIP_SECONDS = 6
FOOTAGE = {
    "gta3_intro_betrayal": {"want": "GTA III intro: the bank job, Catalina turning on Claude (official trailer or own capture)",
                            "game": "gta3", "chapter": "ch08"},
    "gta3_bridge": {"want": "GTA III intro: the convoy and the Callahan Bridge explosion", "game": "gta3", "chapter": "ch08"},
    "gta3_dam": {"want": "GTA III 'The Exchange': the dam and the helicopter (gameplay, no ending cutscene)",
                 "game": "gta3", "chapter": "ch08"},
    "toni_fort_staunton": {"want": "Liberty City Stories 'Bringing the House Down': driving the van through the tunnels",
                           "game": "gtalcs", "chapter": "ch06"},
    "gta3_fort_staunton": {"want": "GTA III free roam: the Fort Staunton construction site", "game": "gta3", "chapter": "ch06"},
    "vcs_base": {"want": "Vice City Stories: Fort Baxter air base, free roam", "game": "gtavcs", "chapter": "ch03"},
    "vc_mansion": {"want": "Vice City: the mansion on Starfish Island, free roam", "game": "gtavc", "chapter": "ch04"},
    "sa_grove_street": {"want": "San Andreas: Grove Street cul-de-sac, free roam", "game": "gtasa", "chapter": "ch05"},
    "sa_bridge_finale": {"want": "San Andreas 'End of the Line': the fire-truck chase (gameplay portion)", "game": "gtasa",
                         "chapter": "ch05"},
    "open_vice_city": {"want": "Opening montage: a Vice City establishing shot (official trailer, licensed or permitted)",
                       "game": "gtavc", "chapter": "ch01"},
    "open_san_andreas": {"want": "Opening montage: a San Andreas establishing shot (official trailer, licensed or permitted)",
                         "game": "gtasa", "chapter": "ch01"},
    "open_liberty_city": {"want": "Opening montage: a Liberty City establishing shot (official trailer, licensed or permitted)",
                          "game": "gta3", "chapter": "ch01"},
}

# Official character art (render review 2026-12-01): optional slots shown in the character tiles and the
# relationship web once the owner registers artwork with its rights (draft/register_footage.py --art).
# Until then each protagonist is a drawn tile: name, game and year over his own world.
ART = {"art_vic": "Victor Vance", "art_tommy": "Tommy Vercetti", "art_cj": "Carl Johnson",
       "art_toni": "Toni Cipriani", "art_mike": "Mike", "art_claude": "Claude"}


def FOOT(slot):
    return {"kind": "_footage", "slot": slot}


def resolve_footage(chs, registered=None):
    """Each footage slot becomes a pipeline 'slot' visual (2026-12-01 render review): the pipeline uses the clip
    once the owner registers it in assets/provenance.json, and skips it until then, so registering footage later
    needs no script change. Rights are checked by the storyboard and again before publishing."""
    for _, _, _, _, segs in chs:
        for sg in segs:
            for i, v in enumerate(sg[2]):
                if v.get("kind") == "_footage":
                    info = FOOTAGE[v["slot"]]
                    sg[2][i] = {"kind": "slot", "id": f"clip_{v['slot']}", "slot": v["slot"], "want": info["want"],
                                "max_seconds": MAX_CLIP_SECONDS}

# ---------------------------------------------------------------- sources (new research, 2026-12-01)
def src(id, title, url, family, note="Read as a search-result excerpt by Claude on 2026-12-01. Not checked by a human."):
    return {"id": id, "type": "secondary", "family": family, "title": title, "url": url, "accessed": TODAY,
            "verified": False, "read_by_assistant": TODAY, "notes": note}

SOURCES = [
    src("S01", "GTA Wiki (gta.wiki) - 3D Universe", "https://gta.wiki/w/3D_Universe", "fan_wiki"),
    src("S02", "GTA Wiki (gta.wiki) - Protagonist", "https://gta.wiki/w/Protagonist", "fan_wiki"),
    src("S03", "GameSpot - GTA protagonists", "https://gamespot.com/articles/gta-protagonists/1100-6486211/", "press"),
    src("S04", "Sportskeeda - 5 GTA characters who appear in multiple 3D-era games",
        "https://www.sportskeeda.com/gta/5-gta-characters-appear-multiple-3d-era-games", "press"),
    src("S05", "GTA Wiki (gta.wiki) - Claude", "https://gta.wiki/w/Claude", "fan_wiki"),
    src("S06", "Giant Bomb - Claude", "https://giantbomb.com/claude/3005-322/", "fan_wiki"),
    src("S07", "GTAForums - copy of Rockstar's 'GTA III: Your Questions Answered - Part One' (Dec 15, 2011)",
        "https://gtaforums.com/topic/495759-gta-iii/", "community",
        "Forum post reproducing Rockstar's Newswire Q&A. Read as a search-result excerpt on 2026-12-01."),
    src("S08", "iGrandTheftAuto - GTA III: Your Questions Answered (Part 1)",
        "https://www.igrandtheftauto.com/news/gtaiii/623/gta-iii-your-questions-answered-part-1/", "press"),
    src("S09", "Kotaku - GTA III's missing missions, how Claude got his look (on Rockstar's 2011 Q&A)",
        "https://kotaku.com/gta-iii-s-missing-missions-how-claude-got-his-look-and-5868550", "press"),
    src("S10", "IMDb - Grand Theft Auto III, plot summary", "https://www.imdb.com/title/tt0277723/plotsummary", "community"),
    src("S11", "Wikipedia - Grand Theft Auto III", "https://en.wikipedia.org/wiki/Grand_Theft_Auto_III", "encyclopedia"),
    src("S12", "Grand Theft Wiki - Introduction (GTA III)", "https://www.grandtheftwiki.com/Introduction_(GTA_III)", "fan_wiki"),
    src("S13", "GTA Wiki (gta.wiki) - Introduction (GTA III)", "https://gta.wiki/w/Introduction_(GTA_III)", "fan_wiki"),
    src("S14", "Giant Bomb - Grand Theft Auto III", "https://giantbomb.com/wiki/Games/Grand_Theft_Auto_III", "fan_wiki"),
    src("S15", "Sportskeeda - Looking at the backstory of the three GTA trilogy protagonists",
        "https://www.sportskeeda.com/gta/looking-backstory-three-gta-trilogy-protagonists", "press"),
    src("S16", "Grand Theft Wiki - Protagonist", "https://www.grandtheftwiki.com/Protagonist", "fan_wiki"),
    src("S17", "Giant Bomb - Carl Johnson", "https://giantbomb.com/carl-johnson/3005-329/", "fan_wiki"),
    src("S18", "Wikipedia - Grand Theft Auto: San Andreas", "https://en.wikipedia.org/wiki/Grand_Theft_Auto:_San_Andreas",
        "encyclopedia"),
    src("S19", "GTA Wiki (gta.wiki) - End of the Line", "https://gta.wiki/w/End_of_the_Line", "fan_wiki"),
    src("S20", "Grand Theft Wiki - End of the Line/Script", "https://www.grandtheftwiki.com/End_of_the_Line/Script", "fan_wiki"),
    src("S21", "Grand Theft Wiki - Los Santos Riots", "https://grandtheftwiki.com/Los_Santos_Riots", "fan_wiki"),
    src("S22", "Sportskeeda - What happened to CJ after GTA San Andreas?",
        "https://www.sportskeeda.com/gta/what-happened-cj-gta-san-andreas", "press"),
    src("S23", "Wikipedia - Grand Theft Auto: Liberty City Stories",
        "https://en.wikipedia.org/wiki/Grand_Theft_Auto:_Liberty_City_Stories", "encyclopedia"),
    src("S24", "GTA Wiki (gta.wiki) - Toni Cipriani (revision of Nov 2026)", "https://gta.wiki/?diff=2300228", "fan_wiki"),
    src("S25", "GTABase - Toni Cipriani", "https://www.gtabase.com/gta-liberty-city-stories/characters/toni-cipriani", "fan_wiki"),
    src("S26", "GTA Wiki (Fandom) - Grand Theft Auto: Liberty City Stories",
        "https://gta.fandom.com/wiki/Grand_Theft_Auto:_Liberty_City_Stories", "fan_wiki"),
    src("S27", "Grand Theft Wiki - Toni Cipriani", "https://www.grandtheftwiki.com/Anthony_Cipriani", "fan_wiki"),
    src("S28", "Wikipedia - Grand Theft Auto Advance", "https://en.wikipedia.org/wiki/Grand_Theft_Auto_Advance", "encyclopedia"),
    src("S29", "GTA Wiki (gta.wiki) - Mike", "https://gta.wiki/wiki/Mike", "fan_wiki"),
    src("S30", "Rockstar Games Wiki (Fandom) - Grand Theft Auto Advance",
        "https://rockstargames.fandom.com/wiki/Grand_Theft_Auto_Advance", "fan_wiki"),
    src("S31", "TV Tropes - Grand Theft Auto Advance", "https://www.tvtropes.org/pmwiki/pmwiki.php/VideoGame/GrandTheftAutoAdvance",
        "community"),
    src("S32", "SVG - The endings of every GTA game explained", "https://svg.com/374435/the-endings-of-every-gta-game-explained", "press"),
    src("S33", "Wikipedia - Tommy Vercetti", "https://en.wikipedia.org/wiki/Tommy_Vercetti", "encyclopedia"),
    src("S34", "SVG - What happened to Tommy Vercetti after GTA: Vice City?",
        "https://www.svg.com/2297619/what-happened-tommy-vercetti-after-gta-vice-city/", "press"),
    src("S35", "Grand Theft Wiki - Tommy Vercetti", "https://www.grandtheftwiki.com/Vercetti", "fan_wiki"),
    src("S36", "IMDb - Grand Theft Auto: Liberty City Stories FAQ (series chronology)", "https://www.imdb.de/title/tt0465482/faq/",
        "community"),
    src("S37", "Codex Gamicus (Fandom) - Carl 'CJ' Johnson", "https://gamicus.fandom.com/wiki/Carl_%22CJ%22_Johnson", "fan_wiki"),
    src("S38", "Writeups.org - Carl 'CJ' Johnson", "https://www.writeups.org/carl-cj-johnson-gta-san-andreas/", "community"),
    src("S39", "IMDb - Grand Theft Auto: San Andreas, plot synopsis", "https://m.imdb.com/title/tt0383385/synopsis", "community"),
    src("S40", "Sportskeeda - Which GTA game has the best ending?", "https://sportskeeda.com/gta/which-gta-game-best-ending", "press"),
    src("S41", "Sportskeeda - 4 missions from GTA San Andreas that have a sad ending",
        "https://sportskeeda.com/gta/4-missions-gta-san-andreas-sad-ending", "press"),
    src("S42", "GTA SA Wiki (Fandom) - Carl Johnson", "https://gta-sa.fandom.com/wiki/Carl_Johnson,_CJ", "fan_wiki"),
    src("S43", "GTA Wiki (gta.wiki) - Carl Johnson (revision)", "https://gta.wiki/?diff=2309845", "fan_wiki"),
    src("S44", "Supercheats - GTA San Andreas finale guide", "https://supercheats.com/guides/grand-theft-auto-san-andreas/finale",
        "community"),
    src("S45", "Grand Theft Wiki - End of the Line", "https://www.grandtheftwiki.com/End_of_the_Line", "fan_wiki"),
    src("S46", "Codex Gamicus (Fandom) - Toni Cipriani", "https://gamicus.fandom.com/wiki/Toni_Cipriani", "fan_wiki"),
    src("S47", "TV Tropes - Leone Crime Family (GTA characters)",
        "https://tvtropes.org/pmwiki/pmwiki.php/Characters/GrandTheftAutoLeoneCrimeFamily", "community"),
    src("S48", "Grand Theft Wiki - Claude", "https://www.grandtheftwiki.com/Claude", "fan_wiki"),
    src("S49", "Grand Theft Wiki - Fido (Claude's alias)", "https://www.grandtheftwiki.com/Fido", "fan_wiki"),
    src("S50", "GTA Wiki community (Fandom) - Grand Theft Auto III", "https://community.fandom.com/wiki/c:gta:Grand_Theft_Auto_III",
        "fan_wiki"),
    src("S51", "Grand Theft Wiki - The Exchange (GTA III)", "https://www.grandtheftwiki.com/The_Exchange_(GTA_III)", "fan_wiki"),
    src("S52", "PowerUp Gaming - Did GTA 3's developer just settle its 25-year ending debate?",
        "https://powerupgaming.co.uk/2026/10/25/did-gta-3-developer-just-settle-its-25-year-ending-debate/", "press"),
    src("S53", "GGRecon - 23 years later, GTA fans think they know what happened to Claude",
        "https://www.ggrecon.com/articles/23-years-later-gta-fans-think-they-know-what-happened-to-claude/", "press"),
    src("S54", "Wikiwand (Wikipedia mirror) - Tommy Vercetti", "https://wikiwand.com/en/articles/Tommy_Vercetti", "encyclopedia"),
    src("S55", "G2A News - All GTA protagonists ranked", "https://www.g2a.com/news/features/all-gta-protagonists-ranked-from-worst-to-best/",
        "press"),
    src("S56", "GamesRadar - Grand Theft Auto: Loose ends", "https://www.gamesradar.com/grand-theft-auto-loose-ends/5", "press"),
    src("S57", "Sportskeeda - 5 GTA San Andreas missions fundamental to the storyline",
        "https://www.sportskeeda.com/gta/5-gta-san-andreas-missions-fundamental-storyline", "press"),
    src("S58", "Grand Theft Wiki - Plot in GTA San Andreas", "https://www.grandtheftwiki.com/Plot_in_GTA_San_Andreas", "fan_wiki"),
    src("S59", "Grand Theft Wiki - Characters in GTA San Andreas", "https://www.grandtheftwiki.com/GTA_San_Andreas_Characters",
        "fan_wiki"),
    src("S60", "Sportskeeda - 5 important GTA San Andreas missions that changed the storyline",
        "https://www.sportskeeda.com/gta/5-important-gta-san-andreas-missions-changed-course-storyline", "press"),
    src("S61", "Rockstar Games Wiki (Fandom) - Grand Theft Auto: Liberty City Stories",
        "https://rockstargames.fandom.com/wiki/Grand_Theft_Auto:_Liberty_City_Stories", "fan_wiki"),
    src("S62", "GTA Wiki (gta.wiki) - Missions in GTA Liberty City Stories", "https://gta.wiki/w/Missions_in_GTA_Liberty_City_Stories",
        "fan_wiki"),
    src("S63", "Grand Theft Wiki - Characters in GTA Liberty City Stories",
        "https://www.grandtheftwiki.com/Characters_in_GTA_Liberty_City_Stories", "fan_wiki"),
    src("S64", "GTA Wiki (Fandom) - Yakuza (3D Universe)", "https://gta.fandom.com/wiki/Yakuza_(3D_Universe)", "fan_wiki"),
    src("S65", "Giant Bomb - Grand Theft Auto: Liberty City Stories", "https://www.giantbomb.com/games/3030-6731/", "fan_wiki"),
    src("S66", "TV Tropes - Grand Theft Auto: San Andreas, tropes 0 to F",
        "https://tvtropes.org/pmwiki/pmwiki.php/GrandTheftAutoSanAndreas/Tropes0ToF", "community"),
    src("S67", "GTA Wiki (Fandom) - The Green Sabre (mission screenshots page)",
        "https://gta.fandom.com/wiki/File:TheGreenSabre-GTASA-SS12.png", "fan_wiki"),
    src("S68", "Sportskeeda - A brief look at Ryder", "https://www.sportskeeda.com/gta/who-s-ryder-gta-san-andreas", "press"),
]

SOURCES += [
    src("S69", "Grand Theft Wiki - Fort Staunton", "https://www.grandtheftwiki.com/Fort_Staunton", "fan_wiki"),
    src("S70", "GTA Wiki (gta.wiki) - Fort Staunton", "https://gta.wiki/w/Fort_Staunton", "fan_wiki"),
    src("S71", "Grand Theft Wiki - Bringing the House Down", "https://www.grandtheftwiki.com/Bringing_The_House_Down",
        "fan_wiki"),
    src("S72", "GTA Wiki (Fandom) - Fort Staunton", "https://gta.fandom.com/wiki/Fort_Staunton", "fan_wiki"),
    src("S73", "Grand Theft Wiki - Getaway (GTA Advance)", "https://www.grandtheftwiki.com/Getaway", "fan_wiki"),
    src("S74", "GTA Wiki (gta.wiki) - Getaway (GTA Advance), with transcript", "https://gta.wiki/w/Getaway", "fan_wiki"),
    src("S75", "GTA Wiki (Fandom) - Grand Theft Auto Advance", "https://gta.fandom.com/wiki/Grand_Theft_Auto_Advance",
        "fan_wiki"),
    src("S76", "Grand Theft Wiki - The Exchange (GTA III)/Script", "https://www.grandtheftwiki.com/The_Exchange_(GTA_III)/Script",
        "fan_wiki"),
    src("S77", "GTA Wiki (gta.wiki) - Farewell, My Love... (with transcript)", "https://gta.wiki/w/Farewell,_My_Love...",
        "fan_wiki"),
    src("S78", "Grand Theft Wiki - The Sicilian Gambit (with script)", "https://www.grandtheftwiki.com/The_Sicilian_Gambit",
        "fan_wiki"),
    src("S79", "GTA Wiki (gta.wiki) - Freedom Flies (GTA Advance)", "https://gta.wiki/w/Freedom_Flies", "fan_wiki"),
    src("S80", "Grand Theft Wiki - 'Another Punch in the Gut for Organized Crime' (Liberty Tree article on 8-Ball's arrest)",
        "https://www.grandtheftwiki.com/Another_Punch_in_the_Gut_for_Organized_Crime", "fan_wiki",
        "Reproduces an article from Rockstar's 2001 GTA III promotional website (Liberty Tree). Read as a search-result "
        "excerpt on 2026-12-01."),
    src("S81", "Rockstar Newswire - Grand Theft Auto III: Your Questions Answered, Part One (Dec 15, 2011)",
        "https://www.rockstargames.com/newswire/article/19861/grand-theft-auto-iii-your-questions-answered-part-one-claude-dar.html",
        "official", "Original Rockstar page. Could not be opened from Claude's workspace (blocked); URL found via GameVicio. "
                    "Wording known from independent reproductions (S07, S08, S52). Owner can open the link to confirm."),
]

# The games themselves: primary sources every story claim cites. Not checked in-game (the owner has no copies).
def game(id, title, locator):
    return {"id": id, "type": "primary_game", "family": "game", "title": title, "locator": locator, "accessed": TODAY,
            "verified": False, "notes": "Not checked in-game. Locator from wiki mission pages; confirm by watching a "
                                        "published playthrough."}

GAME_SOURCES = {
    "gta3": game("S90", "Grand Theft Auto III (2001) - story missions", "GTA III: intro cutscenes through 'The Exchange'"),
    "gtasa": game("S91", "Grand Theft Auto: San Andreas (2004) - story missions",
                  "San Andreas: 'In the Beginning' through 'End of the Line'; Claude in 'Wu Zi Mu' and 'Farewell, My Love...'"),
    "gtalcs": game("S92", "Grand Theft Auto: Liberty City Stories (2005) - story missions",
                   "Liberty City Stories: 'Home Sweet Home' through 'The Sicilian Gambit'; Ma Cipriani's missions"),
    "gta-advance": game("S93", "Grand Theft Auto Advance (2004) - story missions",
                        "GTA Advance: opening missions through 'Freedom Flies'"),
}
SOURCES += list(GAME_SOURCES.values())


def claim(id, text, status, games, sids, evidence=(), spoiler="major", continuity="3D"):
    return {"id": id, "text": text, "status": status, "continuity": continuity, "games": games, "source_ids": sids,
            "spoiler": spoiler,
            "evidence": [{"source_id": s, "status": "matched", "passage": p, "accessed": TODAY} for s, p in evidence]}

CLAIMS = [
    claim("C01", "Rockstar North officially calls the world of the second-generation GTA games the 3D Universe; its "
          "protagonists are Claude, Tommy Vercetti, Carl Johnson, Mike, Toni Cipriani and Victor Vance.",
          "real_world_fact", ["gta3", "gtavc", "gtasa", "gta-advance", "gtalcs", "gtavcs"], ["S01", "S02", "S03"],
          [("S01", "The 3D Universe is the official name given by Rockstar North via the Rockstar Games Newswire ... Its "
                   "protagonists are Claude, Tommy Vercetti, Carl Johnson, Mike, Toni Cipriani and Victor Vance."),
           ("S02", "Protagonist list: Grand Theft Auto III Claude; Vice City Tommy Vercetti; San Andreas Carl Johnson; "
                   "Advance Mike; Liberty City Stories Toni Cipriani; Vice City Stories Victor Vance.")], spoiler="none"),
    claim("C02", "The 3D era began with Grand Theft Auto III and ended with Vice City Stories; the HD Universe is a separate "
          "continuity.", "real_world_fact", ["gta3", "gtavcs"], ["S04", "S01"],
          [("S04", "The 3D era ... started with GTA 3 and ended with Vice City Stories. While the HD Universe is within a "
                   "separate continuity, all games within the 3D era share the same characters.")], spoiler="none"),
    claim("C03", "Story years: Vice City Stories 1984, Vice City 1986, San Andreas 1992, Liberty City Stories 1998, "
          "GTA Advance 2000, GTA III 2001.", "confirmed_canon",
          ["gtavcs", "gtavc", "gtasa", "gtalcs", "gta-advance", "gta3"], ["S36", "S15", "S28", "S23"],
          [("S36", "1984 - GTA: Vice City Stories; 1986 - GTA: Vice City; 1992 - GTA: San Andreas; 1998 - GTA: Liberty City "
                   "Stories; 2000 - GTA Advance; 2001 - Grand Theft Auto III"),
           ("S15", "GTA 3 took place in 2001. GTA Vice City took place in 1986. GTA San Andreas took place in 1992."),
           ("S28", "The game is set in 2000 within Liberty City."),
           ("S23", "The single-player story, set in 1998, follows mobster Toni Cipriani.")], spoiler="none"),
    # ---- CJ
    claim("C07", "In 1992, after five years in Liberty City, Carl 'CJ' Johnson returns to Los Santos after his brother "
          "Sweet tells him their mother has been killed in a drive-by.", "confirmed_canon", ["gtasa"], ["S17", "S18", "S39"],
          [("S17", "In 1992, Carl gets a call from his brother Sweet ... Sweet informs him of the death of their mother, and "
                   "Carl returns to San Andreas to attend the funeral."),
           ("S18", "In 1992, after five years in Liberty City, gangster Carl \"CJ\" Johnson returns to Los Santos following his "
                   "mother's murder.")], spoiler="minor"),
    claim("C08", "On his return, corrupt C.R.A.S.H. officers led by Frank Tenpenny pick CJ up, take his money and make it "
          "clear they are watching him.", "confirmed_canon", ["gtasa"], ["S37", "S38"],
          [("S37", "returns to Los Santos, only to be confronted by members of C.R.A.S.H., consisting of officers Frank "
                   "Tenpenny, Eddie Pulaski and Jimmy Hernandez."),
           ("S38", "Tenpenny and Pulasky 'offered' CJ a ride to intimidate him. They made it clear that they were watching "
                   "him, and stole his cash.")], spoiler="minor"),
    claim("C34", "CJ finds fellow gang members dead and rival gangs dominating the city.", "confirmed_canon", ["gtasa"],
          ["S39", "S18"], [("S39", "returns to the city of Los Santos ... to find numerous fellow gang-members dead and enemy "
                                   "gangs having dominance of the city.")], spoiler="minor"),
    claim("C35", "Two of CJ's oldest friends, Big Smoke and Ryder, have betrayed the Grove Street Families to side with "
          "Tenpenny and the Ballas.", "confirmed_canon", ["gtasa"], ["S40", "S41", "S42"],
          [("S40", "Tenpenny, along with Big Smoke, Ryder, and Ballas conspired to kill CJ's older brother Sweet so that Big "
                   "Smoke could control Grove Street."),
           ("S41", "This mission made it clear to CJ that Ryder had betrayed the Grove Street Families.")]),
    claim("C36", "After that betrayal CJ is exiled from Los Santos and works across the rest of San Andreas.",
          "confirmed_canon", ["gtasa"], ["S43", "S18"],
          [("S43", "Shortly after being exiled from Los Santos ..."),
           ("S18", "three major metropolitan cities: Los Santos, San Fierro, and Las Venturas.")]),
    claim("C09", "Outside Los Santos, CJ's rise runs through San Fierro and Las Venturas, including a casino heist with the "
          "Triads.", "confirmed_canon", ["gtasa"], ["S37", "S18"],
          [("S37", "After CJ and the Triads pull the heist, Carl flies back to Los Santos"),
           ("S18", "three major metropolitan cities: Los Santos, San Fierro, and Las Venturas")]),
    claim("C10", "In 1992 Claude is a street racer who owns a garage in San Fierro; CJ beats him in a race and wins the "
          "garage, and Catalina leaves CJ to go east with Claude.", "confirmed_canon", ["gtasa", "gta3"],
          ["S06", "S15", "S16", "S05"],
          [("S06", "In 1992, Claude meets Catalina, a psychotic bank robber who decides to abandon Carl Johnson so she can "
                   "move to the east coast with Claude."),
           ("S15", "He owned the Doherty Garage back in 1992, before losing it to CJ in a race."),
           ("S16", "Wu Zi Mu - (Carl Johnson partakes in a race with Claude); Farewell, My Love... - (Carl and Claude race "
                   "again, and Claude leaves with his new g[irlfriend])")]),
    claim("C37", "Before the final mission, the Grove Street Families must win back gang territory in Los Santos.",
          "confirmed_canon", ["gtasa"], ["S44", "S45"],
          [("S44", "Before the final mission can be triggered, the Grove Street Families must control the majority of gang "
                   "territory in the city."),
           ("S45", "This phone call is achieved right after atleast 35% gang territory has been acquired by the Grove Street "
                   "Families in Los Santos.")]),
    claim("C38", "Los Santos riots after Tenpenny is acquitted.", "confirmed_canon", ["gtasa"], ["S21", "S18"],
          [("S21", "the riots started because of the acquittal of Frank Tenpenny during 'Riot.'")]),
    claim("C11", "In the final mission CJ kills Big Smoke; Tenpenny flees in a fire truck, crashes off a bridge over Grove "
          "Street and dies, and the riots end.", "confirmed_canon", ["gtasa"], ["S19", "S18", "S21"],
          [("S18", "He drives off in a fire truck, followed by CJ and Sweet, but eventually loses control and crashes over the "
                   "side of a bridge overlooking Grove Street. CJ and his friends watch as Tenpenny dies of his injuries, "
                   "ending the riot."),
           ("S21", "In the final mission of the game, Carl Johnson takes down Big Smoke ... Due to his death, justice is seen "
                   "to be done and the riots subside.")]),
    claim("C12", "Big Smoke's last words: 'When I'm gone, everyone's gonna remember my name, BIG SMOKE!'", "confirmed_canon",
          ["gtasa"], ["S20", "S19"],
          [("S20", "Big Smoke: ... When I'm gone, everyone's gonna remember my name, BIG SMOKE!"),
           ("S19", "With his dying breath, Smoke claims that \"everyone will remember his name\"")]),
    claim("C13", "After the credits CJ is back on Grove Street; Rockstar has not returned to him since, and his later life "
          "is unknown.", "confirmed_canon", ["gtasa"], ["S19", "S22"],
          [("S19", "Following the closing cutscene and credits, Carl is back on Grove Street."),
           ("S22", "After this, the credits roll, and after that, not much is known about the whereabouts of CJ.")]),
    # ---- Toni
    claim("C14", "In 1998 Toni Cipriani returns to Liberty City after four years abroad, laying low after killing a made "
          "man for the Leone family.", "confirmed_canon", ["gtalcs"], ["S23", "S25", "S24"],
          [("S23", "In 1998, Leone mobster Antonio \"Toni\" Cipriani returns to Liberty City after a four-year absence, having "
                   "been forced to live abroad following his murder of a rival made man for the Leone family."),
           ("S25", "He returns to Liberty City in 1998, after four years of living abroad following a murder he commited.")],
          spoiler="minor"),
    claim("C15", "Toni returns to a war between the Leone, Sindacco and Forelli families, which Sicilian Mafia underboss "
          "Massimo Torini has been orchestrating.", "confirmed_canon", ["gtalcs"], ["S23", "S26"],
          [("S23", "Toni later uncovers evidence that Sicilian Mafia underboss Massimo Torini is orchestrating plans for minor "
                   "gangs to take control of the Leones' territory, whilst they're engaged in a war with the Sindacco and "
                   "Forelli families."),
           ("S26", "Salvatore and Toni later kidnap Mayor Hole's assistant ... the Sicilian Mafia controlled both Franco "
                   "Forelli and the Forelli Family, wanting a war between the mob families")]),
    claim("C16", "Toni kills Paulie Sindacco; when Torini kidnaps Mayor O'Donovan, Toni kills Torini at Portland Rock. The "
          "Leones become the city's dominant Mafia family and Toni becomes a capo.", "confirmed_canon", ["gtalcs"],
          ["S26", "S24", "S25"],
          [("S26", "Toni kills Paulie before he can escape by sea ... Salvatore and Toni chase Torini to Portland Rock where "
                   "Toni slays Torini, ending the crisis."),
           ("S24", "As a result, the Leone Family becomes the dominant Mafia organization in Liberty City, and Toni earns "
                   "Salvatore's trust and respect, becoming a Capo within the family."),
           ("S25", "the Leone Family becomes the dominant Mafia in Liberty City, Toni becoming a Capo in the family.")]),
    claim("C17", "In GTA III (2001) Toni is still a Leone capo, older and heavier, and gives work to Claude; at the end of GTA "
          "III the Leone family's fate is unknown.", "confirmed_canon", ["gta3", "gtalcs"], ["S27", "S46", "S47", "S03"],
          [("S27", "Main Affiliations ... Claude (2001) ... Status Alive"),
           ("S46", "By GTA III, Toni is fatter and has aged considerably in the three years that have passed."),
           ("S47", "At the end of GTA III, the Leones' final fate is completely unknown."),
           ("S03", "Appearing first as a high-level member of the Leone Crime Family in GTA III")]),
    # ---- Mike
    claim("C18", "GTA Advance, a top-down Game Boy Advance game, is set in Liberty City in 2000, a year before GTA III, and "
          "is part of the 3D-universe canon.", "real_world_fact", ["gta-advance"], ["S28", "S30"],
          [("S28", "despite this, it is part of the series' \"3D universe\" canon, sharing continuity with the "
                   "three-dimensional games of the franchise ... The game is set in 2000 within Liberty City"),
           ("S30", "Platform(s): Game Boy Advance ... Date takes place: 2000 | Location: Liberty City")], spoiler="none"),
    claim("C19", "Mike and his partner Vinnie have saved enough to leave Liberty City; Vinnie talks him into a few more jobs, "
          "then apparently dies, and Mike works for the city's criminals hunting his killer.", "confirmed_canon",
          ["gta-advance"], ["S28", "S29", "S31"],
          [("S29", "At the beginning of the game, Mike and Vinnie have earned enough money to leave Liberty City"),
           ("S28", "Vinnie convinces Mike to do work for the ... in his quest to avenge the supposed death of his partner, Vinnie"),
           ("S31", "The game then centers on Mike's quest to seek out those who have killed Vinnie, working for multiple "
                   "Liberty City underworld bosses for clues.")]),
    claim("C20", "Vinnie faked his death to leave with all their money and killed Jonnie and Cisco to hide the truth; Mike "
          "kills Vinnie and escapes Liberty City on Cisco's private jet.", "confirmed_canon", ["gta-advance"],
          ["S29", "S30", "S31", "S16"],
          [("S29", "Vinnie explains that he faked his death to leave Liberty City with all their money, but ended up following "
                   "Mike and killing Jonnie and Cisco ... He heads to the airport and finds Cisco's private jet"),
           ("S31", "Mike is able to leave behind the criminal life and start over, but he had to kill his mentor to do it."),
           ("S16", "allied with Cisco, the leader of the Columbian Cartel")]),
    claim("C21", "In GTA Advance 8-Ball is injured and arrested; GTA III opens with 8-Ball in the prison convoy with Claude, "
          "both hands bandaged after an arrest.", "confirmed_canon", ["gta-advance", "gta3"], ["S30", "S32", "S12", "S13"],
          [("S30", "Vinnie's betrayal results in Jonnie and Cisco getting killed and 8-Ball getting injured and arrested."),
           ("S32", "8-Ball, was arrested in a police raid following Mike's flight from Pike Creek."),
           ("S12", "two other inmates: 8-Ball, following an arrest which left both his hands fully bandaged")]),
    claim("C22", "Mike and GTA Advance are never directly referenced in later games.", "confirmed_canon", ["gta-advance"],
          ["S31", "S29"],
          [("S31", "The game has by large been ignored by the official developers, and is never directly referenced in "
                   "subsequent games in the series.")]),
    # ---- Claude
    claim("C39", "Claude does not speak in any of his appearances.", "confirmed_canon", ["gta3", "gtasa"], ["S48", "S56"],
          [("S48", "There is no voice actor for Claude, as he does not speak in either of his appearances."),
           ("S56", "poke harmless fun at his inability to speak (with Carl at one point referring to him as \"a snake "
                   "without a tongue\")")], spoiler="none"),
    claim("C40", "After leaving San Andreas in 1992, Claude and Catalina spend years robbing banks across the country, "
          "mostly around Texas and New Mexico, before returning to Liberty City in 2001.", "confirmed_canon",
          ["gta3", "gtasa"], ["S49", "S05"],
          [("S49", "they depart to engage in a series of robberies across the USA, most of their time was spent around Texas "
                   "and New Mexico. In October 2001, Claude and Catalina return to Liberty City."),
           ("S05", "their destination by October 2001.")]),
    claim("C23", "GTA III opens with Claude and Catalina robbing a bank in Liberty City; Catalina shoots Claude and leaves "
          "him to be arrested.", "confirmed_canon", ["gta3"], ["S06", "S05", "S11"],
          [("S06", "After a bank robbery, Catalina shoots Claude and leaves him to be arrested by the police."),
           ("S05", "At the start of the game, Claude and Catalina robbed a bank in Liberty City.")]),
    claim("C24", "Claude's prison convoy is ambushed by the Colombian Cartel on the Callahan Bridge; a bomb wrecks the bridge "
          "and Claude escapes with 8-Ball.", "confirmed_canon", ["gta3"], ["S12", "S13", "S14"],
          [("S13", "While crossing the Callahan Bridge from Staunton to Portland, the convoy is ambushed by the Colombian "
                   "Cartel ... giving Claude and 8-Ball a chance to escape. However, the Cartel place a bomb on the bridge "
                   "which detonates, destroying the bridge."),
           ("S14", "the player, along with a explosives expert known as 8-Ball, are set free.")]),
    claim("C25", "8-Ball introduces Claude to the Leone family; Salvatore Leone later turns on him and Maria saves him; "
          "Claude joins Asuka Kasen's Yakuza and kills Salvatore.", "confirmed_canon", ["gta3"], ["S11", "S10", "S50"],
          [("S11", "During his escape, Claude befriends explosives expert and fellow convict 8-Ball, who shelters Claude and "
                   "introduces him to the Leone Mafia family for work."),
           ("S10", "Claude is targeted for assassination by his own boss, the elderly Don Salvatore Leone ... Claude is "
                   "unexpectedly rescued by Maria Latore"),
           ("S50", "Asuka wants Claude to prove that his ties with Leone's are completely broken by assassinating Salvatore")]),
    claim("C41", "Catalina and Miguel turn out to be leading the Colombian Cartel.", "confirmed_canon", ["gta3"],
          ["S50", "S14"],
          [("S50", "Claude follows Curly Bob and finds out that Catalina and Miguel are now leaders of the Cartel.")]),
    claim("C26", "In 'The Exchange' Catalina holds Maria for $500,000; Claude destroys Catalina's helicopter, killing her, "
          "and rescues Maria; as they walk away Maria keeps talking until a gunshot is heard and the game ends.",
          "confirmed_canon", ["gta3"], ["S10", "S11", "S51"],
          [("S10", "Claude seemingly kills Catalina, rescues Maria ... gunshots are heard, Maria's voice is silenced, and the "
                   "game ends. It is left ambiguous"),
           ("S11", "Claude escapes, rescues Maria, and destroys the helicopter Catalina attempts to flee in, killing her."),
           ("S51", "She now wants Claude to bring $500,000 to the Cartel mansion")]),
    claim("C28", "In a 2011 Newswire Q&A, Rockstar said of Claude: 'He certainly isn't dead. What else became of him, we "
          "don't know.'", "real_world_fact", ["gta3"], ["S07", "S08", "S53", "S81"],
          [("S07", "Is he dead in the GTAIII canon or he alive? Rockstar says:He certainly isn't dead. What else became of "
                   "him, we don't know."),
           ("S08", "\"He certainly isn't dead. What else became of him, we don't know.\""),
           ("S53", "a 2011 Rockstar Newswire confirmed, \"He certainly isn't dead. What else became of him, we don't know.\"")],
          spoiler="none"),
    claim("C29", "Asked in 2011 whether Claude shot Maria, Rockstar answered: 'Some think he did, and some think he didn't.'",
          "real_world_fact", ["gta3"], ["S07", "S08", "S52", "S81"],
          [("S07", "At the end of Grand theft Auto 3, did Claude actually shoot Maria? Rockstar says:We're not sure about "
                   "this. Some think he did, and some think he didn't."),
           ("S52", "Rockstar again declined to settle it: \"Some think he did, and some think he didn't.\"")]),
    # ---- Tommy (new)
    claim("C33", "Little is known about Tommy's life after 1986, and the games never return to him.", "confirmed_canon",
          ["gtavc", "gtasa"], ["S54", "S35", "S34"],
          [("S54", "Not much is known about Tommy's life after 1986 other than his partnership with Ken being short-lived."),
           ("S35", "Thus nobody knows his later fate."),
           ("S34", "not much is known about Tommy Vercetti's experiences post-\"GTA: Vice City.\"")]),
    claim("C43", "The drive-by that killed CJ's mother was aimed at Sweet, and the getaway car was a green Sabre.",
          "confirmed_canon", ["gtasa"], ["S58", "S40"],
          [("S58", "They decided to do a drive-by shooting on the Johnson House, and they used a green Sabre for the getaway. "
                   "However, Sweet survived, with Beverly being caught in the cross fire instead."),
           ("S40", "conspired to kill CJ's older brother Sweet ... the killers were off target and killed CJ's mother instead.")]),
    claim("C44", "In 'The Green Sabre' CJ finds the car with Big Smoke and Ryder alongside Tenpenny, and Sweet is ambushed "
          "and arrested.", "confirmed_canon", ["gtasa"], ["S57", "S66", "S67"],
          [("S57", "CJ sees the Green Sabre and is able to put the pieces together on who is responsible for killing his "
                   "mother. Unfortunately for CJ, his brother is ambushed"),
           ("S66", "\"The Green Sabre\". Smoke and Ryder are soon revealed to have sold the Families out to Tenpenny and the "
                   "Ballas."),
           ("S67", "Surrounded by the LSPD, CJ is forced to surrender.")]),
    claim("C45", "Undercover government agent Mike Toreno gets Sweet released from prison in return for CJ's work.",
          "confirmed_canon", ["gtasa"], ["S59", "S60"],
          [("S59", "He is arrested by the police, before being released after undercover government agent Michael \"Mike\" "
                   "Toreno arranged for his release in return for a favour from Carl."),
           ("S60", "This mission in GTA San Andreas saw Sweet ultimately getting released and the two brothers being reunited "
                   "again.")]),
    claim("C46", "CJ corners Ryder at Pier 69 in San Fierro and kills him.", "confirmed_canon", ["gtasa"], ["S41", "S68"],
          [("S41", "After killing T-Bone and countless goons, CJ kills Ryder who tries to flee."),
           ("S68", "CJ eventually cornered Ryder at Pier 69, who tries to flee the scene.")]),
    claim("C47", "Toni's mother, unimpressed with him, puts a hit on her own son; it is called off once he is made.",
          "confirmed_canon", ["gtalcs"], ["S61", "S62"],
          [("S61", "Ma is still not impressed and calls a hit on Toni ... Toni becomes a made man in the Leones having Ma call "
                   "that hit off Toni."),
           ("S62", "A disappointed Ma informs Toni that she's put a hit on Toni ... Making Toni ... Ma's Hitmen cease "
                   "attempting to kill Toni")], spoiler="minor"),
    claim("C48", "On Salvatore's orders Toni kills the Forelli-controlled mayor and campaigns for Donald Love, who loses to "
          "Miles O'Donovan; the new mayor has Salvatore arrested, and Toni keeps working for him in prison, posing as his "
          "lawyer.", "confirmed_canon", ["gtalcs"], ["S23", "S24", "S63", "S65"],
          [("S23", "Toni soon finds himself entrusted with killing the city's mayor, controlled by the Forellis, and "
                   "assisting media mogul Donald Love into becoming his replacement."),
           ("S24", "Love loses the race due to his connections to organized crime ... O'Donovan promptly has Salvatore arrested "
                   "... Toni remains loyal to his boss and continues to accept jobs from him in prison, where he poses as "
                   "Salvatore's lawyer."),
           ("S65", "Donald loses the election and goes bankrupt as a result. After Donald loses the election Salvatore is "
                   "arrested.")]),
    claim("C49", "After the rescue, Salvatore makes Mayor O'Donovan grant the Leone family protection.", "confirmed_canon",
          ["gtalcs"], ["S23", "S63"],
          [("S23", "In return, Salvatore demands that O'Donovan grant his family protection, which he reluctantly accepts to "
                   "do."),
           ("S63", "O'Donovan is kidnapped by the Sicilian Mafia but is rescued by Salvatore and Toni, with O'Donovan then "
                   "under the thumb of Salvatore.")]),
    claim("C50", "Donald Love has Claude kill Yakuza co-leader Kenji Kasen while posing as the Cartel, to start a "
          "Yakuza-Cartel war that drives down property prices.", "confirmed_canon", ["gta3"], ["S11", "S10", "S14", "S64"],
          [("S11", "Donald hires Claude to assassinate Kenji under the guise of a Cartel attack to start a gang war that will "
                   "allow Donald to obtain construction sites for his businesses."),
           ("S14", "Love asks Claude to get a Cartel gang car and assassinate Kenji Kasen, in hopes the Yakuza will blame the "
                   "Cartel and start a bloody turf war that will drive down real-estate prices."),
           ("S64", "Claude then begins to work for Donald Love, who has Claude kill Kenji while disguised as a Cartel member "
                   "to start a gang war which would drive down property prices.")]),
    claim("C52", "GTA III characters including 8-Ball and Asuka Kasen reappear in GTA Advance.", "confirmed_canon",
          ["gta-advance", "gta3"], ["S30", "S64"],
          [("S30", "some of the GTA III characters re-appearing in the game, including bomb-shop owner 8-Ball and the Yakuza "
                   "co-leader Asuka Kasen."),
           ("S64", "The Yakuza ... appears in Grand Theft Auto III, Grand Theft Auto Advance and Grand Theft Auto: Liberty City "
                   "Stories.")]),
    claim("C53", "By 1992 Tommy has sent Ken Rosenberg to rehab in San Andreas and will not take his calls.",
          "confirmed_canon", ["gtavc", "gtasa"], ["S35", "S33", "S34"],
          [("S35", "Tommy eventually sends Ken into rehab at the Fort Carson Medical Center in Fort Carson, San Andreas, later "
                   "refusing to answer his telephone calls."),
           ("S34", "\"The Introduction\" in which we see lawyer Ken Rosenberg trying to call Tommy via a payphone.")]),
    claim("C54", "On Donald Love's orders, Toni drives a van of 8-Ball's explosives into old subway tunnels under Fort "
          "Staunton, and the district on Staunton Island is largely destroyed.", "confirmed_canon", ["gtalcs"],
          ["S69", "S70", "S71", "S23"],
          [("S69", "Fort Staunton was destroyed by Toni Cipriani in GTA Liberty City Stories, after he placed several "
                   "explosives in an abandoned subway line connected to an unfinished section of the Porter Tunnel. Many "
                   "buildings, including the opera house, were destroyed. Donald Love, who secretly gave Cipriani the orders"),
           ("S71", "Toni returns to 8-Ball who has all the explosives ready. Donald Love phones 8-Ball and informs Toni that "
                   "the weakest points under Fort Staunton is the new Porter Tunnel development and the old subway tunnels."),
           ("S23", "Fort Staunton, initially a 'Little Italy' district in the game, until events later in the storyline "
                   "lead to it being mostly destroyed and becoming a construction site by 2001.")]),
    claim("C55", "In GTA III (2001), Fort Staunton is a construction site for the Staunton Plaza redevelopment, run by "
          "Panlantic Construction, a front for the Colombian Cartel, which controls the area.", "confirmed_canon",
          ["gta3", "gtalcs"], ["S72", "S69", "S23"],
          [("S72", "the Panlantic Construction Company eventually moved in to redevelop Fort Staunton, clearing away nearly "
                   "all remnants of the district to start the construction of Staunton Plaza ... By this time, the Colombian "
                   "Cartel has full control of the Fort Staunton area."),
           ("S69", "In GTA III, set in 2001, the area is in the process of demolition of old buildings and large-scale "
                   "redevelopment with the construction of Staunton Plaza")]),
    claim("C56", "When Mike arrives to meet Vinnie before they leave the city, Vinnie's car explodes.", "confirmed_canon",
          ["gta-advance"], ["S73", "S74", "S75"],
          [("S73", "Vinnie's car explode shortly after Mike arrived."),
           ("S74", "OH MY GOD! VINNIE! NOOOOOOOOOOO!!! Mike witnesses Vinnie's death"),
           ("S75", "During one of these missions, Vinnie is apparently killed in a car bomb, taking his and Mike's money with "
                   "him.")]),
    claim("C57", "In an October 2026 interview with MattJ155, GTA III's former technical director Obbe Vermeij said: "
          "'Yeah, he kills her obviously. That's the joke.' Rockstar has not confirmed it.", "real_world_fact", ["gta3"],
          ["S52"],
          [("S52", "Speaking to MattJ155 in an interview marking GTA 3's 25th anniversary, Obbe Vermeij was unequivocal ... "
                   "'Yeah, he kills her obviously. That's the joke,' he said.")]),
    claim("C58", "At Portland Rock, Torini flees to a helicopter and Toni destroys it, killing him.", "confirmed_canon",
          ["gtalcs"], ["S78", "S63"],
          [("S78", "Torini escapes to a helicopter with Toni eventually destroying the helicopter, thus killing Torini in the "
                   "process."),
           ("S63", "Torini is killed by Salvatore and Toni after attempting to take the mayor hostage.")]),
    # ---- across the six (interpretation)
    claim("C30", "Every one of the six is betrayed by someone close: Martinez frames Vic, Lance turns on Tommy, Big Smoke "
          "and Ryder turn on CJ, Toni's mother puts a hit on him, Vinnie fakes his death on Mike, and Catalina shoots "
          "Claude.", "interpretation",
          ["gtavcs", "gtavc", "gtasa", "gtalcs", "gta-advance", "gta3"], ["S40", "S29", "S06", "S03", "S61"],
          [("S40", "Tenpenny, along with Big Smoke, Ryder, and Ballas conspired to kill CJ's older brother Sweet"),
           ("S29", "Vinnie explains that he faked his death to leave Liberty City with all their money"),
           ("S06", "After a bank robbery, Catalina shoots Claude and leaves him to be arrested by the police.")]),
    claim("C42", "Toni is the exception in loyalty: despite his mother's hit, he never turns on the Leones; even with "
          "Salvatore in prison he keeps working for him.", "interpretation", ["gtalcs"],
          ["S55", "S24"], [("S55", "Toni Cipriani (GTA: Liberty City Stories) - Fiercely loyal to his crime family"),
                           ("S24", "Toni remains loyal to his boss and continues to accept jobs from him in prison")]),
]

# Episode 1 claims carried over (new ids C1xx; their sources become S1xx)
CARRY = ["C10", "C11", "C31", "C53", "C47", "C15", "C16", "C50", "C38", "C65", "C32", "C20", "C18", "C19", "C21",
         "C22", "C44", "C45", "C23", "C48", "C03", "C52", "C12", "C13", "C41", "C35", "C58", "C63", "C59", "C60",
         "C62"]


def carry_over():
    d = json.load(open(os.path.join(EP1, "research.json")))
    s1 = {s["id"]: s for s in d["sources"]}
    c1 = {c["id"]: c for c in d["claims"]}
    smap, claims, sources = {}, [], []
    for old in CARRY:
        c = json.loads(json.dumps(c1[old]))
        for sid in c["source_ids"]:
            if sid not in smap:
                smap[sid] = f"S{100 + int(sid[1:])}"
                s = dict(s1[sid], id=smap[sid])
                s["notes"] = (s.get("notes", "") + f" Carried over from episode 1 ({sid}).").strip()
                sources.append(s)
        c["source_ids"] = [smap[s] for s in c["source_ids"]]
        for e in c.get("evidence", []):
            e["source_id"] = smap.get(e["source_id"], e["source_id"])
        c["notes"] = (c.get("notes", "") + f" Carried over from episode 1 ({old}).").strip()
        c["id"] = f"C{100 + int(old[1:])}"
        claims.append(c)
    return claims, sources

# shorthand for carried ids
def E(old): return f"C{100 + int(old[1:])}"

# ---------------------------------------------------------------- visuals
# Rule for this episode: protagonists are never drawn. No faces, no signature outfits, no likenesses: places, objects,
# hands and anonymous silhouettes from behind only. Prompts name no game characters, brands or logos.
CITY_VC = ("Fictional 1980s subtropical coastal city at dusk: pastel art-deco hotels, palm silhouettes, neon in pink and teal "
           "with no letters")
CITY_LC = "Fictional East Coast American city of the late 1990s: brick tenements, elevated rail, wet streets, sodium streetlights"

CHAPTERS = [
 ("ch01", "Six Lives, One World", "Hook: six protagonists whose stories cross.", 90, [
  # Opening (render review 2026-12-01): establish the games at once. A fast montage of the three worlds in their
  # own looks, then the six as a relationship web, then their tiles. The four original illustrations are kept
  # here, hidden, because paid images are cached by prompt and order; they first appear in their own chapters.
  ("Six criminals. One shared world. Seventeen years of story, from 1984 to 2001.", ["C01", "C03"],
   [hide(ill("Atmospheric, non-graphic. Six empty chairs in a row in a dim interrogation-style room, a single hanging lamp, each chair "
        "with a different small object on its seat: a folded army cap, a gold wristwatch, a green bandana, a fedora, a set of car "
        "keys, a cracked leather glove. No people. No text.", id="img_six_chairs", motion="zoom_in")),
    FOOT("open_vice_city"),
    frame("VICE CITY", "1984", "img_tower", "vice_city", "zoom_in"),
    frame("VICE CITY", "1986", "img_mansion", "vice_city", "zoom_to:0.5,0.4,0.3"),
    FOOT("open_san_andreas"),
    frame("SAN ANDREAS", "1992", "img_culdesac", "san_andreas", "pan_right"),
    frame("LAS VENTURAS", "1992", "img_casino", "san_andreas", "zoom_in"),
    FOOT("open_liberty_city"),
    frame("LIBERTY CITY", "1998", "img_pier", "liberty_city", "pan_left"),
    frame("GTA ADVANCE", "2000", "img_topdown", "handheld", "zoom_in"),
    frame("LIBERTY CITY", "2001", "img_construction", "liberty_city", "zoom_out")]),
  ("One of them dies in another's opening scene.", [E("C20")],
   [hide(ill("Somber, non-graphic. Night at a fictional 1980s harbour: a briefcase lying open and empty on wet wooden boards, "
        "scattered cash blown by the wind, distant flashing police lights. No people, no bodies.", id="img_empty_case")), web(1, ["dies"], bg="img_mansion", look="vice_city")]),
  ("One wins another's garage in a street race, and loses his girlfriend to him.", ["C10"],
   [hide(ill("Dynamic, non-graphic. Two generic early-1990s sports cars side by side at a night street-race start line on a steep "
        "hilly city street, headlights glaring, a waving flag in silhouette. No logos, no readable plates.", id="img_race")), web(2, ["garage"], bg="img_race", look="san_andreas")]),
  ("And one gives jobs to a silent newcomer who will end up killing his boss.", ["C17", "C25"],
   [hide(ill("Moody, non-graphic. A red-checked tablecloth in an empty late-1990s Italian restaurant back room, an envelope of cash "
        "and a single key pushed across the table, smoke from an ashtray. No people.", id="img_envelope")), web(3, ["jobs"], bg="img_envelope", look="liberty_city")]),
  ("These are the six protagonists of Grand Theft Auto's 3D era: how they rose, how their stories ended, and what "
   "happened after.", ["C01"],
   [tiles("THE SIX", reveal=True),
    dict(card("title", "EVERY 3D-ERA PROTAGONIST", ["How they rose & what happened after"], motion="zoom_in"),
         bg_of="img_tower", look="vice_city")]),
  ("Full spoilers ahead for all six games. Nothing here spoils GTA VI.", [E("C52")],
   [dict(card("map", "ONE SHARED WORLD", motion="none", reveal=True), markers=[
       {"label": "VICE CITY", "sub": "1984 · 1986", "lonlat": [-80.2, 25.8], "look": "vice_city"},
       {"label": "SAN ANDREAS", "sub": "1992", "lonlat": [-118.2, 34.0], "look": "san_andreas"},
       {"label": "LIBERTY CITY", "sub": "1998 · 2000 · 2001", "lonlat": [-74.0, 40.7], "look": "liberty_city",
        "side": "left"}])], {"pause_after": 0.8}),
 ]),
 ("ch02", "One Universe", "Continuity and the story-order timeline.", 80, [
  ("Rockstar calls this world the 3D Universe. It began with Grand Theft Auto III and ended with Vice City Stories.",
   ["C01", "C02"], [CARD, frame("THE 3D UNIVERSE", "1984 – 2001", "img_mansion", "vice_city", "zoom_out")]),
  ("It is its own continuity. Before it came the 2D Universe, the original top-down games. After it came the HD "
   "Universe, from GTA IV to GTA VI. Both reuse the city names, but their stories don't connect to these six.",
   ["C02", E("C03"), E("C52")],
   [dict(card("worlds", "THREE SEPARATE WORLDS", reveal=True, cues=["2D", "HD"]), panels=[
       {"title": "2D UNIVERSE", "sub": "the top-down originals", "look": "handheld", "image": "img_topdown", "at": 2},
       {"title": "3D UNIVERSE", "sub": "1984 – 2001", "look": "vice_city", "image": "img_tower", "focus": True,
        "badge": "THIS VIDEO", "at": 1},
       {"title": "HD UNIVERSE", "sub": "GTA IV, V and VI", "look": "hd_universe", "at": 3}])]),
  ("So we'll go in story order, not release order: 1984 and 1986 in Vice City, 1992 in San Andreas, then 1998, 2000 and "
   "2001 in Liberty City.", ["C03"],
   [dict(card("timeline", "STORY ORDER", reveal=True, cues=["1984", "1986", "1992", "1998", "2000", "2001"]),
         id="v_timeline", events=[
       {"year": 1984, "label": "VIC", "sub": "Vice City Stories", "look": "vice_city"},
       {"year": 1986, "label": "TOMMY", "sub": "Vice City", "look": "vice_city"},
       {"year": 1992, "label": "CJ", "sub": "San Andreas", "look": "san_andreas"},
       {"year": 1998, "label": "TONI", "sub": "Liberty City Stories", "look": "liberty_city"},
       {"year": 2000, "label": "MIKE", "sub": "GTA Advance", "look": "handheld"},
       {"year": 2001, "label": "CLAUDE", "sub": "GTA III", "look": "liberty_city"}])]),
 ]),
 ("ch03", "Victor Vance: The Soldier", "1984. The man who wanted out.", 270, [
  ("Victor Vance is a corporal in the U.S. Army, stationed at Fort Baxter outside Vice City.", [E("C10")],
   [CARD, ill("Calm, non-graphic. A fictional 1980s army base by a subtropical coast at dawn: chain-link fence, a guard tower, "
              "olive barracks, palm trees beyond, a single folded uniform on a footlocker in the foreground. No people, no insignia.",
              id="img_base"), FOOT("vcs_base")]),
  ("He's there for family. His brother Pete needs asthma medication, and Vic needs the money.", [E("C31")],
   [case_file("VICTOR VANCE", "Vice City Stories", 1984, "Vice City", "Army corporal", "img_base")]),
  ("His sergeant, Jerry Martinez, exploits that, making Vic the middleman in a drug business on the base, then "
   "framing him. Vic is dishonorably discharged.", [E("C11")],
   [ill("Tense, non-graphic. A drab 1980s army office desk: a discharge form with a red stamp (no legible words), a dog tag "
        "chain, a ceiling fan's shadow, harsh light through blinds. No people.", id="img_discharge")]),
  ("With nowhere else to go, Vic works for a trailer-park gang boss. When that boss is killed, Vic and his brother "
   "Lance take over his businesses as the Vance Crime Family.", [E("C53")],
   [ill("Gritty, non-graphic. A run-down 1980s trailer park at the edge of a subtropical city at sunset: rusted trailers, a "
        "chain-link fence, a pickup truck, the neon skyline far behind. No people.", id="img_trailer")]),
  ("Vic keeps saying he wants out of the drug game. Every job pulls him deeper in.", [E("C47")],
   [reuse("img_trailer", "pan_left")]),
  ("Then Vic and Lance steal Martinez's cocaine, which turns out to belong to the Mendez brothers, the city's most "
   "powerful drug kingpins.", [E("C12"), E("C13")],
   [ill("Tense, non-graphic. A downtown 1980s office tower at night with a lit penthouse, seen from a dark parking lot, a "
        "stack of taped packages in an open car trunk in the foreground. No people, no text on the building.", id="img_tower")]),
  ("To turn the brothers against Martinez, Lance pastes the sergeant's photo onto a government ID and passes him off as a "
   "federal drug agent.", [E("C41")],
   [ill("Close-up, playful but tense, non-graphic. A generic laminated ID card on a desk with a blank photo square, scissors, "
        "a glue stick and a cut-out portrait silhouette with no face details, under a desk lamp. No readable text.",
        id="img_fake_id")]),
  ("The brothers turn on the Vances, and the war that follows costs Vic dearly: Louise, the woman he loves, dies after "
   "the Mendez brothers kidnap her.", [E("C15"), E("C16"), E("C50")],
   [ill("Somber, non-graphic. Rain on the window of a 1980s apartment at night, a single wilting flower in a glass on the sill, "
        "a downtown tower lit up in the distance. No people.", id="img_rain_window")]),
  ("In the final mission, Vic attacks the Mendez Building and kills Diego Mendez and Jerry Martinez on the roof.", [E("C38")],
   [ill("Dramatic, non-graphic. A fictional 1980s downtown skyscraper rooftop at night seen from a distance, a military-style "
        "helicopter silhouette circling, searchlights, smoke drifting. No people visible.", id="img_rooftop")]),
  ("Afterward, Lance suggests hiding the leftover cocaine to sell later. Vic's answer: I am not interested.", [E("C65")],
   [card("stamp", "“I AM NOT INTERESTED.”", ["VIC VANCE, 1984"], bg_of="img_rooftop")]),
  ("Vic and Lance agree to leave town and lay low.", [E("C32")], [reuse("img_rain_window", "pan_right")]),
  ("What happened after? Two years later, Vic is the dealer at a Vice City drug deal, and he's killed in the ambush that "
   "opens the next game. The games never show how he got back in.", [E("C32"), E("C20")],
   [reuse("img_empty_case", "zoom_in"), outcome("KILLED, 1986", "img_empty_case")], {"pause_after": 0.8}),
 ]),
 ("ch04", "Tommy Vercetti: The Inheritor", "1986. The man who took the city.", 230, [
  ("Vice City is twenty-four carat gold these days. That's how Sonny Forelli sends Tommy Vercetti south in 1986.",
   [E("C63"), E("C19")],
   [CARD, card("stamp", "\u201cTWENTY-FOUR CARAT GOLD.\u201d", ["SONNY FORELLI, 1986"], bg_of="img_release")]),
  ("Tommy has just served fifteen years in prison. His job is to oversee a drug deal and expand the family's business.",
   [E("C18"), E("C19")],
   [ill("Moody, non-graphic. A 1980s prison release: a steel gate opening onto a grey northern street, a paper bag of "
        "belongings on a bench, a cold sky. No people.", id="img_release"),
    case_file("TOMMY VERCETTI", "Vice City", 1986, "Vice City", "Mob soldier, just out of prison", "img_release")]),
  ("That's the deal where Vic Vance dies. It's ambushed, and the money and the cocaine are gone.", [E("C20")],
   [reuse("img_empty_case", "pan_left")]),
  ("Teaming up with Lance Vance, Vic's brother, Tommy learns that Ricardo Diaz's gang carried out the ambush.", [E("C21")],
   [ill("Lavish, tense, non-graphic. The grand marble foyer of a fictional 1980s island mansion at night, a sweeping double "
        "staircase, gold fixtures, a chandelier, palm shadows on the walls. No people.", id="img_mansion")]),
  ("While hunting Diaz, Tommy takes side jobs. A developer named Avery Carrington has him start a gang war at a "
   "funeral, just to drive property prices down. Avery's young protégé, Donald Love, takes notes.", [E("C35"), E("C59")],
   [ill("Somber, non-graphic. A 1980s cemetery under palm trees at noon, mourners' umbrellas abandoned on the grass, a "
        "small open notebook and pen left on a bench in the foreground. No people.", id="img_funeral")]),
  ("Then Tommy and Lance storm Diaz's mansion and kill him, and Tommy takes over the mansion and Diaz's empire.", [E("C22")],
   [reuse("img_mansion", "zoom_to:0.5,0.4,0.5"), FOOT("vc_mansion")]),
  ("With Diaz gone, Tommy builds his own empire. His crew even robs El Banco Corrupto Grande: the big corrupt bank.", [E("C58")],
   [dict(card("title", "EL BANCO CORRUPTO GRANDE", ["\u201cthe big corrupt bank\u201d"]), bg_of="img_print")]),
  ("His businesses range from a film studio to a print works turning out fake money.",
   [E("C44"), E("C45"), E("C48")],
   [ill("Neon, energetic, non-graphic. A 1980s print shop at night, a press spitting out sheets of generic green banknotes "
        "with no real designs or text, stacks of cash, pink neon light through a window. No people.", id="img_print")]),
  ("All that money gets Sonny's attention. When he comes to collect, Lance betrays Tommy, and Tommy kills them both, ending 1986 as the most powerful man "
   "in Vice City.", [E("C23"), E("C48")],
   [reuse("img_mansion", "zoom_out"), card("stamp", "1986: THE TOP", [""], bg_of="img_mansion")]),
  ("What happened after? By 1992 he has sent his lawyer, Ken Rosenberg, to rehab in San Andreas, "
   "and he won't take Ken's calls.", ["C53"],
   [ill("Lonely, non-graphic. A desert payphone outside a small 1990s rehab clinic at dusk, the receiver dangling off its hook, "
        "long shadows, heat haze. No people.", id="img_payphone")]),
  ("The games never return to him. As far as anyone knows, he's still out there.", ["C33"],
   [outcome("FATE: UNKNOWN", "img_payphone")], {"pause_after": 0.8}),
 ]),
 ("ch05", "Carl Johnson: The One Who Came Home", "1992. The man who went back for his family.", 290, [
  ("In 1992, Carl Johnson gets a call from his brother Sweet: their mother has been killed in a drive-by.", ["C07"],
   [CARD, ill("Warm but somber, non-graphic. A modest early-1990s suburban cul-de-sac in a sunny West Coast city at golden hour, "
              "small houses with chain-link fences, a single bunch of flowers on a front porch step. No people.",
              id="img_culdesac")]),
  ("After five years in Liberty City, CJ comes home to Los Santos for the funeral.", ["C07"],
   [case_file("CARL JOHNSON", "San Andreas", 1992, "Los Santos", "A gang member who left", "img_culdesac")]),
  ("Before he even gets home, Frank Tenpenny's corrupt C.R.A.S.H. unit picks him up, takes his money and makes it "
   "clear they're watching him.", ["C08"],
   [ill("Tense, non-graphic. The back seat of an early-1990s unmarked police car at night, seen through the rear window: "
        "a city street rolling past, a cheap badge on the dashboard with no insignia, an empty wallet on the seat. No people.",
        id="img_squadcar")]),
  ("Grove Street is falling apart: friends are dead, and rival gangs run the neighborhood.", ["C34"], [reuse("img_culdesac", "pan_left")]),
  ("CJ starts asking questions. The drive-by that killed his mother was meant for Sweet, and the getaway car was a green "
   "Sabre.", ["C43"],
   [ill("Ominous, non-graphic. A dark green early-1970s-style muscle car parked half inside a dim garage at dusk, its "
        "headlights off, a single bare bulb overhead. No logos, no readable plates, no people.", id="img_sabre")]),
  ("When CJ finally finds that car, Big Smoke and Ryder, two of his oldest friends, are standing beside Tenpenny. Sweet is "
   "ambushed and arrested.", ["C44", "C35"], [card("rows", "THE BETRAYAL", rows=[["BIG SMOKE", "childhood friend"], ["RYDER", "childhood friend"],
                                                ["SIDED WITH", "Tenpenny and the Ballas"]], reveal=True,
                  bg_of="img_squadcar")]),
  ("With Sweet behind bars, CJ is forced out of Los Santos, and his rise happens across the rest of the state.", ["C36"],
   [ill("Wide, hopeful, non-graphic. A long early-1990s desert highway at dawn leading toward a distant hilly bay city with a "
        "large suspension bridge, an old car's taillights heading away. No people visible.", id="img_highway"),
    dict(card("map", "CJ'S ROAD, 1992", motion="none", reveal=True), outline="none", route=True, loop=True, markers=[
        {"label": "LOS SANTOS", "sub": "home, then exile", "x": 0.6, "y": 0.6, "look": "san_andreas"},
        {"label": "SAN FIERRO", "sub": "Ryder, the garage", "x": 0.2, "y": 0.36, "look": "san_andreas"},
        {"label": "LAS VENTURAS", "sub": "the casino heist", "x": 0.66, "y": 0.26, "look": "san_andreas"}])]),
  ("Along the way, government agent Mike Toreno offers a deal: work for him, and Sweet gets out of prison.", ["C45"],
   [reuse("img_squadcar", "pan_right")]),
  ("In San Fierro, CJ settles one score. He corners Ryder at Pier 69 and kills him.", ["C46"],
   [ill("Foggy, non-graphic. A wooden pier on a hilly bay city's waterfront at night in fog, a lone forklift and stacked crates, "
        "a suspension bridge glowing in the distance. No people.", id="img_pier69")]),
  ("He picks up a garage there too, won in a street race from a silent racer named Claude, nine years before GTA "
   "III. Claude's new girlfriend Catalina leaves CJ to go east with him.", ["C10"],
   [reuse("img_race", "zoom_in")]),
  ("Then it's on to Las Venturas, where he pulls off a casino heist with the Triads.", ["C09"],
   [ill("Glittering, non-graphic. A fictional early-1990s desert casino strip at night, a generic casino tower with abstract "
        "lights and no readable signs, a vault door glinting in the foreground. No people.", id="img_casino")]),
  ("Through all of it, Toreno keeps his word. Sweet is released, and the brothers take Grove Street's territory back.", ["C45", "C37"],
   [reuse("img_culdesac", "zoom_out"), FOOT("sa_grove_street")]),
  ("Then justice fails. When Tenpenny is acquitted in court, the city erupts in riots.", ["C38"],
   [ill("Chaotic, non-graphic. Smoke over an early-1990s city skyline at dusk, a burning car far in the distance, helicopters "
        "with searchlights, an empty street in the foreground littered with debris. No people visible.", id="img_riot")]),
  ("In the final mission, CJ kills Big Smoke, who dies insisting that everyone will remember his name.", ["C11", "C12"],
   [card("stamp", "“EVERYONE'S GONNA REMEMBER MY NAME.”", ["BIG SMOKE, 1992"], bg_of="img_riot")]),
  ("Tenpenny flees in a fire truck, crashes off a bridge over Grove Street, and dies there. The riots end.", ["C11"],
   [reuse("img_riot", "pan_right"), FOOT("sa_bridge_finale")]),
  ("After the credits, CJ is back on Grove Street. Rockstar has never shown him again.", ["C13"],
   [reuse("img_culdesac", "zoom_in"), outcome("HOME", "img_culdesac")], {"pause_after": 0.8}),
 ]),
 ("ch06", "Toni Cipriani: The Loyal Soldier", "1998. The man who stayed loyal.", 270, [
  ("Toni Cipriani's own mother puts a hit on him.", ["C47"],
   [CARD, ill("Darkly comic, non-graphic. A small Italian restaurant kitchen in the late 1990s, a pot simmering on the stove, "
              "a rolling pin and a framed family photo turned face-down on the counter. No people.", id="img_ma_kitchen")]),
  ("She's unimpressed with her son, and she only calls it off once he's made.", ["C47"],
   [case_file("TONI CIPRIANI", "Liberty City Stories", 1998, "Liberty City", "Mob soldier back from hiding", "img_ma_kitchen")]),
  ("That's his welcome home. It's 1998, and Toni is back in Liberty City after four years laying low abroad. He'd "
   "killed a made man for the Leones.", ["C14", "C03"],
   [ill("Cold, moody, non-graphic. " + CITY_LC + ", a ferry arriving at a foggy pier at dawn, a single suitcase on the "
        "dock. No people.", id="img_pier")]),
  ("He walks straight into a three-way war between the Leones and two rival families, the Sindaccos and the Forellis.", ["C15"],
   [card("rows", "THE WAR, 1998", rows=[["LEONE", "Toni's family"], ["SINDACCO", "rival family"], ["FORELLI", "rival family"]],
         reveal=True, bg_of="img_pier")]),
  ("On Salvatore's orders, he kills the mayor, who is in the Forellis' pocket, and campaigns for the Leones' candidate, "
   "Donald Love.", ["C48"],
   [ill("Retro, non-graphic. Late-1990s election campaign posters peeling on a brick wall at night with abstract shapes "
        "instead of faces or words, confetti in a puddle, a campaign van parked below. No people, no readable text.",
        id="img_campaign")]),
  ("Love loses, and the new mayor has Salvatore arrested. Toni keeps taking orders anyway, visiting him in prison posing as "
   "his lawyer.", ["C48"], [reuse("img_campaign", "pan_left")]),
  ("Love, meanwhile, has his own job for Toni: a van full of 8-Ball's explosives, driven into old subway tunnels under Fort "
   "Staunton, a whole neighborhood on Staunton Island. The district comes down.", ["C54"],
   [ill("Dramatic, non-graphic. A dark disused subway tunnel with old tiled walls, a delivery van parked on the tracks with "
        "its rear doors open, dust falling from the ceiling, a faint orange glow far down the tunnel. No people.",
        id="img_tunnel"), FOOT("toni_fort_staunton")]),
  ("If you played GTA III first, you've already seen what's left. Three years later, Fort Staunton is a fenced-off "
   "construction site, held through a front company for the Colombian Cartel.", ["C55"],
   [ill("Bleak, non-graphic. A fenced-off urban construction site at dusk on a fictional East Coast island, cranes, a huge "
        "excavated pit, the shells of a few old brick buildings at the edge, generic hoardings with no logos or text. "
        "No people.", id="img_construction"), FOOT("gta3_fort_staunton"),
    dict(card("compare", "FORT STAUNTON", motion="none", reveal=True, cues=["Three"]),
         left={"label": "1998", "sub": "Liberty City Stories: the tunnels", "image": "img_tunnel", "look": "liberty_city"},
         right={"label": "2001", "sub": "GTA III: a fenced-off construction site", "image": "img_construction",
                "look": "liberty_city"})]),
  ("Back in the war, Toni kills Paulie Sindacco, head of a rival family. But the families were never the real enemy.", ["C16"], [reuse("img_envelope", "zoom_in")]),
  ("Behind the whole war is the Sicilian Mafia: its underboss, Massimo Torini, has been setting the families against each "
   "other.", ["C15"],
   [ill("Shadowy, non-graphic. A grand old-world office at night with heavy curtains, a chessboard mid-game on a desk, three "
        "pieces knocked over, a single lamp. No people.", id="img_chess")]),
  ("When Torini kidnaps the new mayor, Toni and Salvatore chase him out to the lighthouse on Portland Rock, and Toni "
   "shoots down his escape helicopter.", ["C16", "C58"],
   [ill("Stormy, dramatic, non-graphic. A small rocky island with a lighthouse in a dark harbour at night, its beam cutting "
        "through rain, a speedboat wake heading toward it. No people.", id="img_lighthouse")]),
  ("The rescued mayor has to grant the Leones protection.", ["C49"], [reuse("img_lighthouse", "zoom_out")]),
  ("The Leones come out as the city's dominant Mafia family, and Toni is made a capo.", ["C16"],
   [card("stamp", "MADE CAPO", ["LIBERTY CITY, 1998"], bg_of="img_chess")]),
  ("What happened after? Three years later, in GTA III, Toni is still a Leone capo, older and heavier, and he's giving jobs "
   "to a newcomer named Claude.", ["C17"],
   [reuse("img_envelope", "pan_left")]),
  ("That's the last we see of him. By the end of GTA III, the Leone family's fate is unknown.", ["C17"],
   [outcome("LAST SEEN, 2001", "img_envelope")], {"pause_after": 0.8}),
 ]),
 ("ch07", "Mike: The Forgotten One", "2000. The man who got out.", 200, [
  ("Mike arrives to meet his partner Vinnie, and watches Vinnie's car explode.", ["C56"],
   [CARD, ill("Somber, non-graphic. A burned-out late-1990s car in an empty city parking lot at dawn, smoke still rising, a "
              "single duffel bag left on the ground nearby. No people, no bodies.", id="img_burned_car")]),
  ("They had saved enough to quit crime for good, and they were supposed to leave Liberty City that day.", ["C19", "C56"],
   [case_file("MIKE", "GTA Advance", 2000, "Liberty City", "Small-time criminal", "img_burned_car")]),
  ("His game, GTA Advance, is the odd one out. It looks like the old top-down 2D games, but its story belongs to the"
   " 3D Universe: Liberty City, 2000, a year before GTA III. The story decides the continuity, not the camera.", ["C18"],
   [ill("Nostalgic, non-graphic. A top-down view of a fictional late-1990s city block at night drawn like a vintage "
        "pixel-art map, with tiny cars and streetlights and no text or logos.", id="img_topdown")]),
  ("Mike goes to work for the city's criminals, hunting whoever killed his friend.", ["C19"],
   [reuse("img_topdown", "pan_left")]),
  ("Familiar faces show up, including the bomb maker 8-Ball and Asuka Kasen of the Yakuza.", ["C52"],
   [reuse("img_topdown", "pan_right")]),
  ("The truth is worse. Vinnie faked his death to run off with all their money, and killed people to keep Mike from finding "
   "out.", ["C20"],
   [card("rows", "WHAT VINNIE DID", rows=[["FAKED", "his own death"], ["TOOK", "all their money"],
                                          ["KILLED", "to keep it hidden"]], reveal=True, bg_of="img_burned_car")]),
  ("Mike kills Vinnie and escapes Liberty City on a cartel boss's private jet.", ["C20"],
   [ill("Bittersweet, non-graphic. A small private jet taking off from a fictional city airport at sunrise, the skyline "
        "behind it, a lone duffel bag left on the tarmac. No people.", id="img_jet")]),
  ("One loose thread: Mike's ally 8-Ball ends the game injured and arrested. A year later, GTA III opens with 8-Ball in a "
   "prison van, both hands bandaged, sitting next to Claude.", ["C21"],
   [ill("Gritty, non-graphic. The inside of a late-1990s police prison van at night, two empty benches, a pair of handcuffs "
        "on one, a roll of white bandage on the other, rain on the small barred window. No people.", id="img_van")]),
  ("Mike himself is never mentioned again.", ["C22"], [outcome("ESCAPED", "img_jet")], {"pause_after": 0.8}),
 ]),
 ("ch08", "Claude: The Silent One", "2001. The man who never spoke.", 280, [
  ("The first thing that happens to Claude in GTA III: his girlfriend shoots him.", ["C23"],
   [CARD, ill("Tense, non-graphic. A dark alley behind a city bank at night, a dropped canvas money bag on wet pavement, a "
              "getaway car's taillights disappearing around the corner. No people.", id="img_alley"),
    FOOT("gta3_intro_betrayal")]),
  ("It's 2001. He and Catalina have just robbed a bank in Liberty City, and she leaves him there for the police.",
   ["C23"],
   [case_file("CLAUDE", "GTA III", 2001, "Liberty City", "Bank robber, betrayed", "img_alley")]),
  ("Claude never speaks, so his past comes from others. After that 1992 street race, he and Catalina spent years "
   "robbing banks across the country.", ["C39", "C40"],
   [ill("Moody, non-graphic. An anonymous man seen only from behind as a dark silhouette, standing at the edge of a "
        "broken bridge at night, rain, city lights across the water. No face, no recognisable clothing details.",
        id="img_bridge")]),
  ("On the way to prison, his convoy is ambushed and the Callahan Bridge is bombed. Claude escapes with a fellow "
   "prisoner, 8-Ball.", ["C24"],
   [reuse("img_van", "zoom_out"), reuse("img_bridge", "zoom_in"), FOOT("gta3_bridge")]),
  ("8-Ball gets him work with the Leone family, and he rises fast.", ["C25"], [reuse("img_envelope", "pan_right")]),
  ("Then Don Salvatore Leone turns on him, and Salvatore's wife Maria saves his life.", ["C25"],
   [card("rows", "CLAUDE'S BOSSES", rows=[["LEONE FAMILY", "turned on him"], ["THE YAKUZA", "next employer"]],
         reveal=True, bg_of="img_bridge")]),
  ("Claude goes to work for the Yakuza. His first job for them is killing Salvatore.", ["C25"],
   [ill("Sleek, non-graphic. A modern 2001 high-rise condo terrace at night overlooking a fictional East Coast city, a "
        "katana on a stand and a single paper lantern. No people.", id="img_condo")]),
  ("Then Donald Love hires him to kill Asuka's brother Kenji while posing as the Cartel, so the two gangs go to war and "
   "property prices fall.", ["C50"],
   [reuse("img_construction", "zoom_in")]),
  ("It's the trick Love watched Avery Carrington use in Vice City fifteen years earlier. The apprentice learned his lesson.",
   [E("C62"), E("C59")],
   [dict(card("compare", "THE SAME PLAYBOOK", motion="none", reveal=True, cues=["apprentice"]),
         left={"label": "1986 · VICE CITY", "sub": "Avery starts a gang war", "image": "img_funeral", "look": "vice_city"},
         right={"label": "2001 · LIBERTY CITY", "sub": "Love starts a gang war", "image": "img_condo",
                "look": "liberty_city"})]),
  ("And the trail leads back to Catalina, who is now running the Colombian Cartel.", ["C41"],
   [reuse("img_alley", "zoom_in")]),
  ("In the final mission, she holds Maria and demands half a million dollars.", ["C26"],
   [ill("Dramatic, non-graphic. A huge concrete dam at night with floodlights, a helicopter silhouette rising from the top, "
        "a briefcase on the ground in the foreground. No people visible.", id="img_dam")]),
  ("Claude brings down her helicopter, killing her, and rescues Maria.", ["C26"],
   [reuse("img_dam", "zoom_out"), FOOT("gta3_dam")]),
  ("As they walk away, Maria starts complaining. A gunshot. Black screen.", ["C26"],
   [reuse("img_dam", "zoom_to:0.5,0.7,0.6")], {"pause_after": 1.5}),
  ("Asked in 2011 whether Claude shot her, Rockstar said: some think he did, and some think he didn't.", ["C29"],
   [card("stamp", "\u201cSOME THINK HE DID, AND SOME THINK HE DIDN'T.\u201d", ["ROCKSTAR, 2011"], bg_of="img_dam")]),
  ("In 2026, the game's former technical director, Obbe Vermeij, was blunter in an interview: he kills her, obviously. "
   "Rockstar itself has never confirmed it.", ["C57", "C29"],
   [card("stamp", "\u201cHE KILLS HER OBVIOUSLY.\u201d", ["FORMER TECHNICAL DIRECTOR, 2026"], bg_of="img_dam")]),
  ("Asked whether Claude survived, Rockstar was clearer: he certainly isn't dead. What else became of him, they don't know.",
   ["C28"], [outcome("ALIVE. WHEREABOUTS UNKNOWN.", "img_bridge")], {"pause_after": 0.8}),
 ]),
 ("ch09", "What They Share", "The pattern across six lives.", 140, [
  ("Six protagonists, and every one of them is betrayed by someone close.", ["C30"],
   [CARD, dict(web(4), motion="zoom_in")]),
  ("A sergeant framed Vic. Lance turned on Tommy. Big Smoke and Ryder turned on CJ. Toni's own mother put a hit on him. "
   "Vinnie faked his death on Mike. And Catalina left Claude for the police.", ["C30", "C47"],
   [card("rows", "BETRAYED BY", rows=[["VIC", "his sergeant", "sergeant"], ["TOMMY", "Lance", "Lance"],
                                      ["CJ", "Big Smoke and Ryder", "Ryder"], ["TONI", "his own mother", "mother"],
                                      ["MIKE", "Vinnie", "Vinnie"], ["CLAUDE", "Catalina", "Catalina"]], reveal=True,
         bg_of="img_alley")]),
  ("Toni is the exception in a different way. Even after his own mother's hit, he never turns on the Leones.", ["C42"],
   [reuse("img_chess", "pan_left")]),
  ("And only one of the six is shown dying: Vic, in the first minutes of Vice City.", [E("C20")],
   [reuse("img_empty_case", "zoom_in")]),
  ("The rest simply walk out of their stories. Tommy stops answering calls, CJ stays on Grove Street, Toni fades from view, "
   "Mike flies away, and Claude walks off after a gunshot.", ["C33", "C13", "C17", "C20", "C26"],
   [dict(tiles("LAST SEEN", reveal=True, tags=["KILLED, 1986", "NOT TAKING CALLS", "GROVE STREET", "A CAPO, 2001",
                                                "ON A JET OUT", "ALIVE, WHEREABOUTS UNKNOWN"]),
         cues=["Tommy", "CJ", "Toni", "Mike", "Claude"])]),
  ("That's what makes this world special. One man's ending is another's opening scene, and six games add up to a "
   "single seventeen-year criminal history.", ["C01", "C03"],
   [dict(web(4, heading="ONE STORY, SIX LIVES"), motion="zoom_out")]),
  ("Then it stops. The 3D Universe's timeline ends in 2001, Rockstar's next games started a new world from scratch, "
   "and none of these six has been seen since.", ["C02", "C03"],
   [reuse("v_timeline", "zoom_out")]),
  ("Which of the six got the best ending? And whose story do you wish Rockstar had finished? Tell us in the comments.",
   ["C01"],
   [dict(card("title", "UNPLAYED HISTORY", ["Sources for every claim are linked in the description."]),
         bg_of="img_mansion", look="vice_city")], {"pause_after": 4.0}),
 ]),
]


# Transcript and script checks for the claims the review flagged (2026-12-01)
EXTRA_EVIDENCE = {
    "C10": [("S77", "Catalina: It's too late. I don't love you no more. I love another, OK?")],
    "C26": [("S76", "Maria: I broke a nail, and my hair is ruined! You can believe that? This one cost me fifty dolla... "
                    "*gunshot*")],
    "C20": [("S79", "Mike leaves Liberty City, and remembers his friends, the bar-tender Jonnie, and Cisco, both killed, and "
                    "8-Ball, who was arrested.")],
    "C21": [("S79", "8-Ball, who was arrested."),
            ("S80", "In a short struggle, the criminal's hands were badly damaged when a policeman accidentally poured hot fat "
                    "on them. He appeared in court with both hands wrapped in bandages.")],
    "C16": [("S78", "Torini escapes to a helicopter with Toni eventually destroying the helicopter, thus killing Torini")],
}


def add_extra_evidence(claims):
    for c in claims:
        for sid, passage in EXTRA_EVIDENCE.get(c["id"], []):
            if sid not in c["source_ids"]:
                c["source_ids"].append(sid)
            c["evidence"].append({"source_id": sid, "status": "matched", "passage": passage, "accessed": TODAY})
    return claims


def with_game_sources(claims):
    for c in claims:
        if c["status"] == "confirmed_canon":
            for g in c["games"]:
                if g in GAME_SOURCES and GAME_SOURCES[g]["id"] not in c["source_ids"]:
                    c["source_ids"].append(GAME_SOURCES[g]["id"])
                    c["evidence"].append({"source_id": GAME_SOURCES[g]["id"], "status": "discovered"})
    return claims


SPEECH_WPS = 167 / 60   # measured speaking pace at 0.9 in the episode 1 production run
MAX_HOLD = 7.5           # house pacing rule: seconds on one shot before it moves on
REFRAMES = ["zoom_to:0.3,0.4,0.5", "pan_left", "zoom_to:0.7,0.55,0.5", "zoom_out", "zoom_to:0.5,0.3,0.45", "pan_right"]


def engagement_pass(chs):
    """Same free pass as episode 1: a long line gets a second, reframed shot of its own image (never a paid image)."""
    k = 0
    for cid, _, _, _, segs in chs:
        for i, sg in enumerate(segs):
            visuals = sg[2]
            if len(sg) > 3 and sg[3].get("pause_after", 0) >= 3:
                continue  # the end card holds
            secs = len(sg[0].split()) / SPEECH_WPS + (sg[3].get("pause_after", 0.45) if len(sg) > 3 else 0.45)
            def shots():
                n = 0
                for v in visuals:
                    if v.get("show") is False or v.get("kind") == "slot":
                        continue
                    n += len(graphics.steps(v)) if v.get("reveal") and v.get("style") in graphics.STYLES else 1
                return n
            while secs / max(shots(), 1) > MAX_HOLD:
                src = next((v for v in reversed(visuals) if v.get("kind") in ("illustration", "reuse")), None)
                bg = next((v.get("bg_of") for v in reversed(visuals) if v.get("bg_of")), None)
                if src is None and bg is None:
                    break
                of = (src["of"] if src.get("kind") == "reuse" else src["id"]) if src else bg
                visuals.append(reuse(of, REFRAMES[k % len(REFRAMES)]))
                k += 1


def registered_footage():
    path = os.path.join(EP, "assets", "provenance.json")
    if not os.path.exists(path):
        return set()
    return {a["id"] for a in json.load(open(path)).get("assets", []) if a.get("kind") == "user_gameplay_video"}


resolve_footage(CHAPTERS, registered_footage())
engagement_pass(CHAPTERS)


def dossier():
    carried, carried_sources = carry_over()
    return {"topic": "Every 3D-Era GTA Protagonist: How They Rose & What Happened After",
            "scope": "The six protagonists of the 3D Universe (Vice City Stories, Vice City, San Andreas, Liberty City Stories, "
                     "GTA Advance, GTA III), in story order. 2D and HD universes mentioned only as separate continuities; "
                     "no GTA VI story content.",
            "research_status": "Research pass by Claude on 2026-12-01 from search-result excerpts (two or more sources per "
                               "story claim); Vic and Tommy claims carried over from episode 1 with their evidence. Nothing "
                               "checked in-game or by a human.",
            "thesis": "Six criminals in one shared world: five undone by someone close, one who stayed loyal.",
            "sources": SOURCES + carried_sources, "claims": with_game_sources(add_extra_evidence(CLAIMS)) + carried,
            "open_questions": ["Human check option: watch the key cutscenes in a published playthrough (viewing only) for "
                               "C10, C11/C12, C16, C20, C21, C26."]}


def build():
    prod = load_production(os.path.join(EP, "production.json"))
    dos = dossier()
    json.dump(dos, open(os.path.join(EP, "research.json"), "w"), indent=2, ensure_ascii=False)
    rep = validate_dossier(dos, prod)
    outline = {"title": prod["title"], "chapters": [
        {"id": cid, "title": t, "purpose": p, "target_words": tw,
         "claim_ids": sorted({c for seg in segs for c in seg[1]}, key=lambda x: int(x[1:]))}
        for cid, t, p, tw, segs in CHAPTERS]}
    chapters, results, earlier = [], [], []
    for (cid, t, p, tw, segs), och in zip(CHAPTERS, outline["chapters"]):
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
    print("dossier:", rep.get("structurally_valid"), rep.get("readiness_counts"), "escalate:", rep.get("escalate"))
    for e in rep.get("errors", [])[:20]: print("  dossier error:", e)
    print("outline:", orep["passed"], orep["errors"][:5])
    for r in results:
        print(r["chapter"], r["words"], "OK" if r["passed"] else r["errors"], r["warnings"][:3])
    print("omit:", [o for d in deps for o in d["omit"]])
    words = sum(r["words"] for r in results)
    print("total words", words, "~min at 154 wpm overall:", round(words / 154, 1))
    if orep["passed"] and all(r["passed"] for r in results):
        script = assemble_script(prod, {"chapters": outline["chapters"]}, chapters)
        script["status"] = "EDITORIALLY APPROVED by the owner (2026-12-01, final polish applied); paid production not yet authorized"
        json.dump(script, open(os.path.join(EP, "script.json"), "w"), indent=2, ensure_ascii=False)
        json.dump({"status": "EDITORIALLY APPROVED (2026-12-01)", "chapters": outline["chapters"]},
                  open(os.path.join(EP, "outline.json"), "w"), indent=2, ensure_ascii=False)
        print(len(script["scenes"]), "scenes written")
