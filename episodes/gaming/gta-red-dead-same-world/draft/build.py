"""Episode 5 builder: "Are GTA and Red Dead the Same World?" (every cross-reference, 2004-2026).
Writes research.json, outline.json, script.json and SOURCES.md (offline, free).

Research: Claude (agent), 2026-12-22. Evidence passages are condensed from what the WebFetch summaries of
each page returned in that session (paraphrase mixed with the page's own words). Sources marked "reused" were
read for episodes 3-4 and are cited for the same fact only.
Experiment (channel/playbook.md, 2026-12-21): 20-25 s cold open. Everything else follows the house style.
Run from the repo root: python3 episodes/gaming/gta-red-dead-same-world/draft/build.py"""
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
TODAY = "2026-12-22"

SOURCES = []


def src(sid, family, title, url, published="not stated", how="Fetched by Claude (WebFetch summary)", on=TODAY):
    SOURCES.append({"id": sid, "type": "secondary", "family": family,
                    "title": title, "url": url, "accessed": on, "verified": False, "read_by_assistant": on,
                    "notes": f"{how} on {on}. Published {published}. Title may be abbreviated. Not checked by a human."})


src("S01", "press", "Kotaku - GTA 6 includes compelling evidence that it's set in the same universe as Red Dead Redemption (Zack Zwiezen)",
    "https://kotaku.com/gta-6-includes-compelling-evidence-that-its-set-in-the-same-universe-as-red-dead-redemption-2000758912",
    "2026-11-20")
src("S02", "fan_wiki", "GTABase - All Red Dead Redemption 2 references in GTA 6",
    "https://www.gtabase.com/gta-6/articles/all-red-dead-redemption-2-references-in-gta-6", "no date on the page")
src("S03", "press", "Beebom - Is GTA 6 connected to RDR 2? Shared universe theory and lore explained (Sagnik Adhikary)",
    "https://beebom.com/gta-6-red-dead-redemption-2-shared-universe-connection/", "2026-11-22")
src("S04", "press", "GamesRadar+ - GTA 6's new trailer has a blink-and-you'll-miss-it reference to Red Dead Redemption 2 (Kaan Serin)",
    "https://www.gamesradar.com/games/grand-theft-auto/gta-6s-new-trailer-has-a-blink-and-youll-miss-it-reference-to-red-dead-redemption-2-further-proving-theyre-set-in-the-same-universe",
    "2025-05-08")
src("S05", "fan_wiki", "gta.wiki - J. Marston", "https://gta.wiki/w/J._Marston")
src("S06", "press", "PC Gamer - A mystery that went unnoticed for 7 years has Red Dead Redemption 2 players working furiously (Andy Chalk)",
    "https://www.pcgamer.com/games/action/a-mystery-that-went-unnoticed-for-7-years-has-red-dead-redemption-2-players-working-furiously-to-make-the-connection-between-spiderwebs-telegraph-poles-guitars-and-maybe-even-grand-theft-auto-5",
    "2026-01-05")
src("S07", "press", "Hypebeast - Red Dead Redemption 2 developer speaks on viral 'Spider Dream Mystery'",
    "https://hypebeast.com/2026/1/rockstar-games-red-dead-redemption-2-dev-speaks-viral-spider-dream-mystery", "January 2026 (URL)")
src("S08", "fan_wiki", "gta.wiki - Red Dead (cross-references between the series)", "https://gta.wiki/w/Red_Dead")
src("S09", "press", "Den of Geek - The wild GTA 6 theory that connects Rockstar's biggest franchises (Isabella Ardetto)",
    "https://www.denofgeek.com/games/wild-gta-6-theory-connects-rockstars-biggest-franchises/", "2026-06-29")
src("S10", "press", "Inverse - GTA and Red Dead Redemption shared universe (Danny Paez)",
    "https://www.inverse.com/gaming/gta-6-release-date-red-dead-redemption-shared-universe/amp", "2020-05-18, updated 2024-02-20")
src("S11", "press", "Dexerto - Red Dead Redemption 2's biggest mystery continues in GTA 6 as new clues discovered (Michael Gwilliam)",
    "https://www.dexerto.com/gta/red-dead-redemption-2s-biggest-mystery-continues-in-gta-6-as-new-clues-discovered-3434473/",
    "2026-12-07")
src("S12", "press", "TheGamer via OpenCritic - Red Dead Redemption 2 almost included a reference to GTA 6 (George Foster)",
    "https://opencritic.com/news/26671/red-dead-redemption-2-almost-included-a-reference-to-gta-6-and-fans-have-only-just-discovered-it",
    "2026-01-31")
src("S13", "press", "GamesRadar+ - GTA Online players discover a Red Dead Redemption Easter egg (Alyssa Mercante)",
    "https://www.gamesradar.com/uk/gta-online-players-discover-a-red-dead-redemption-easter-egg/", "2021-06-24")
src("S14", "press", "Screen Rant - GTA Marston Easter egg and Red Dead Redemption 3 (Ernesto Camacho IV)",
    "https://screenrant.com/gta-marston-easter-egg-red-dead-redemption-3/", "2022-02-01")
src("S15", "press", "Game Rant - Red Dead Redemption Easter eggs in GTA 5 (Ben Grindle)",
    "https://gamerant.com/red-dead-redemption-easter-eggs-gta-5/", "2021-07-28")
src("S16", "press", "Sportskeeda - 5 GTA Easter eggs that link with Red Dead Redemption's universe",
    "https://sportskeeda.com/gta/gta-easter-eggs-link-red-dead-redemption-s-universe", "no date on the page")
src("S17", "press", "SVG - GTA Easter eggs you missed in other games (Shawn Farner)",
    "https://www.svg.com/142585/gta-easter-eggs-you-missed-in-other-games", "2019-01-10, updated 2019-01-22")
src("S18", "press", "Xbox Wire - Red Dead Redemption 2 now available on Xbox One",
    "https://news.xbox.com/en-us/2018/10/26/red-dead-redemption-2-now-available-on-xbox-one", "2018-10-26")
src("S19", "press", "GameSpot - Red Dead Redemption turns 10 years old",
    "https://gamespot.com/articles/red-dead-redemption-turns-10-years-old/1100-6477391/", "May 18 (2020, the tenth anniversary)")
src("S20", "press", "TechCrunch - Red Dead Redemption Undead Nightmare: October 26",
    "https://techcrunch.com/2010/10/14/red-dead-redemption-undead-nightmare-october-26/amp/", "2010-10-14")
src("S21", "press", "Push Square - Red Dead Redemption 2: what year does the story take place in?",
    "https://www.pushsquare.com/guides/red-dead-redemption-2-what-year-does-the-story-take-place-in", "2018-11-08, updated 2025-01-14")
src("S22", "press", "SteamDB news - 'We enter a new chapter': Take-Two puts GTA VI day one at $3.79 billion",
    "https://steamdb.com/en/home/gta-6-take-two-day-one-record", "2026-11-20")
src("S23", "press", "Axios - Grand Theft Auto V turns 10", "https://www.axios.com/2023/09/16/grand-theft-auto-v-turns-10",
    "2023-09-16", how="Read by Claude for episode 3 (reused, same fact)", on="2026-12-08")
src("S24", "press", "CBR - Red Dead Redemption's Bigfoot mission", "https://www.cbr.com/red-dead-bigfoot-mission-tragic-side-quest/",
    "2020-04-16", how="Read by Claude for episode 4 (reused, same fact)", on="2026-12-15")
src("S25", "fan_wiki", "GTABase - The Last One", "https://gtabase.com/grand-theft-auto-v/strangers/the-last-one",
    how="Read by Claude for episode 4 (reused, same fact)", on="2026-12-15")
src("S27", "press", "WorthPlaying - Red Dead Revolver (PS2/Xbox) ships to stores",
    "https://worthplaying.com/article/2004/5/4/news/16831-red-dead-revolver-ps2xbox-ships-to-stores", "2004-05-04")
src("S26", "fan_wiki", "GTA Myths Wiki - Bigfoot (GTA San Andreas)", "https://gta-myths.fandom.com/wiki/Bigfoot_(GTA_San_Andreas)",
    how="Read by Claude for episode 4 (reused, same fact)", on="2026-12-15")


def claim(id, text, evidence, games=(), status="real_world_fact", continuity=None, spoiler="none", notes=None):
    c = {"id": id, "text": text, "status": status, "games": list(games),
         "source_ids": list(dict.fromkeys(s for s, _ in evidence)), "spoiler": spoiler, "continuity": continuity,
         "evidence": [{"source_id": s, "status": "matched", "passage": p, "accessed": TODAY} for s, p in evidence]}
    if notes:
        c["notes"] = notes
    return c


CLAIMS = [
    # ---- before GTA V
    claim("C01", "A chapter of Red Dead Revolver (2004) is called 'End of the Line', the same name as the last mission of GTA: "
          "San Andreas.",
          [("S08", "Red Dead Revolver: chapter 'End of the Line' shares its name with the last mission of San Andreas."),
           ("S27", "Red Dead Revolver shipped to North American stores; listing release date May 3, 2004; PlayStation 2 and Xbox.")],
          ["rdr-revolver", "gtasa"]),
    claim("C02", "GTA IV's in-game TV show Spittoon reuses footage from Red Dead Revolver's story missions.",
          [("S08", "GTA IV: the Spittoon TV show reuses Red Dead Revolver story mission footage.")], ["gta4", "rdr-revolver"]),
    claim("C03", "Red Dead Redemption first came out on May 18, 2010, for PS3 and Xbox 360; it is set in 1911.",
          [("S19", "First released for PS3 and Xbox 360 on this day in 2010 (article dated May 18, the tenth anniversary)."),
           ("S21", "Red Dead Redemption 2 is set in 1899, prior to the events of Red Dead Redemption, which takes place in 1911.")],
          ["rdr"]),
    claim("C04", "Undead Nightmare, released October 26, 2010, includes a Sasquatch hunt.",
          [("S20", "October 26. That's when the Undead Nightmare DLC for Red Dead Redemption will be released on Xbox Live and PSN."),
           ("S24", "An old frontiersman warns John that Sasquatch are dangerous; John hunts them.")], ["rdr-un"]),
    claim("C05", "An Undead Nightmare achievement called 'Six Years In The Making' refers to San Andreas's Bigfoot myth.",
          [("S08", "Undead Nightmare: the 'Six Years In The Making' achievement references San Andreas' Bigfoot."),
           ("S26", "The myth was discussed since the game was released in 2004.")],
          ["rdr-un", "gtasa"]),
    # ---- GTA V and Online
    claim("C06", "Grand Theft Auto V came out on September 17, 2013.",
          [("S23", "GTA V was originally released on Sept. 17, 2013, for the Xbox 360 and PlayStation 3")], ["gta5"]),
    claim("C07", "In GTA V, a bookshelf in Franklin's house in the Vinewood Hills holds a book called 'Red Dead' by 'J. Marston'.",
          [("S05", "The book appears as a generic texture on the book shelves inside Franklin Clinton's residence on 3671 "
                   "Whispymound Drive; title Red Dead, author J. Marston."),
           ("S15", "A blue hardback labeled Red Dead by J. Marston is in the book collection in Franklin's Vinewood Hills house."),
           ("S14", "In Franklin's apartment in GTA 5, a bookshelf holds a book titled Red Dead by J Marston."),
           ("S04", "GTA 5 has many Red Dead books on its bookshelves, written by a J. Marston.")], ["gta5"]),
    claim("C08", "Fans and writers read 'J. Marston' as Jack Marston, the bookish son in Red Dead Redemption, and Screen Rant "
          "wondered whether it hinted at a third Red Dead game.",
          [("S05", "The author is vaguely named after Red Dead Redemption protagonists John Marston and John 'Jack' Marston Jr."),
           ("S15", "The article suggests it more likely refers to Jack Marston."),
           ("S10", "The article suggests Jack Marston, a bookworm in RDR 2, wrote it."),
           ("S14", "Could even be a teaser for the yet-to-be-announced Red Dead Redemption 3; more of a hint regarding Jack's "
                   "fate than a full-blown confirmation.")], ["gta5"], status="fan_theory", continuity="HD"),
    claim("C09", "GTA V's Sandy Shores has an Armadillo Avenue and a Cholla Springs Avenue, named after Red Dead places.",
          [("S08", "Sandy Shores has Cholla Springs Avenue and Armadillo Avenue."),
           ("S15", "Cholla Springs Avenue and Armadillo Avenue take their names from Red Dead locations.")], ["gta5"]),
    claim("C10", "The surname of GTA V's Michael De Santa nods to Captain De Santa, a villain in Red Dead Redemption.",
          [("S15", "The De Santa surname: Michael's family name nods to Red Dead's antagonist."),
           ("S08", "Other nods include the De Santa surname; Red Dead Redemption's shootout is named Captain De Santa's Downfall.")],
          ["gta5", "rdr"]),
    claim("C11", "A film called Capolavoro, shown in GTA V's cinemas, uses Red Dead Redemption footage, opening on the Blackwater "
          "clock tower.",
          [("S08", "The Capolavoro movie features Red Dead Redemption footage."),
           ("S15", "The opening scenes of this cinema film show the Blackwater Plaza clock tower from the game.")], ["gta5"]),
    claim("C12", "The Sasquatch hunter from Undead Nightmare returns in a GTA V side mission, which sends Franklin after a "
          "Sasquatch that turns out to be a man in a costume.",
          [("S08", "GTA V: Sasquatch Hunter and The Last Sasquatch return from Undead Nightmare in a side mission."),
           ("S10", "The Sasquatch Hunter appears in Undead Nightmare and GTA 5, looking nearly identical in both."),
           ("S25", "Unlocked after achieving 100% completion. Franklin pulls off its head and finds a man in a costume.")],
          ["gta5", "rdr-un"], spoiler="minor"),
    claim("C13", "Some people in GTA V and GTA Online wear a red John Marston T-shirt; GamesRadar reported the find in 2021.",
          [("S13", "A GTA Online player has discovered a Red Dead Redemption character in the game, in the form of merch worn by "
                   "NPCs (24 June 2021)."),
           ("S15", "A Mr. Spoke bike rental vendor at Vespucci Beach wears a red tribute shirt; other NPCs in GTA Online also wear it."),
           ("S16", "Some NPCs wear a red John Marston shirt, notably in the mission Daddy's Little Girl.")], ["gta5", "gtao"]),
    claim("C14", "In GTA Online's character creator, John Marston can be picked as your character's father; the GTA wiki calls "
          "this non-canon.",
          [("S16", "In the Heritage system, John Marston is one of the possible fathers a player could choose."),
           ("S15", "John Marston can also be picked as the player's father in GTA Online's character creation."),
           ("S08", "GTA Online: a John Marston father option appears in character creation, which the page says is non-canon.")],
          ["gtao"]),
    # ---- RDR2
    claim("C15", "Red Dead Redemption 2 came out on October 26, 2018, and is set in 1899.",
          [("S18", "We're excited to announce that Red Dead Redemption 2 is now available worldwide for Xbox One (October 26, 2018)."),
           ("S21", "Red Dead Redemption 2 is set in 1899.")], ["rdr2"]),
    claim("C16", "In Red Dead Redemption 2, Dutch gives the alias 'Aiden O'Malley', the name of a character in GTA IV.",
          [("S17", "Dutch gives the name Aiden O'Malley when asked for his name on Guarma; also a character in GTA 4's Tunnel of "
                   "Death mission."),
           ("S08", "Dutch's alias Aiden O'Malley comes from GTA IV.")], ["rdr2", "gta4"], spoiler="minor"),
    claim("C17", "Red Dead Redemption 2's serial killer, Edmund Lowry Jr., echoes GTA IV's serial killer, Eddie Low.",
          [("S17", "RDR2's serial killer Edmund Lowry resembles GTA 4's serial killer, Eddie Low."),
           ("S08", "Edmund Lowry Jr. is named after GTA IV's Eddie Low.")], ["rdr2", "gta4"]),
    claim("C18", "In Red Dead Redemption 2, a stranger called Francis Sinclair has a birthmark, and his cabin has a drawing of time "
          "travel beneath a bald man with a birthmark; fans link it to Kraff, the figure behind GTA's Epsilon Program.",
          [("S10", "Francis Sinclair in RDR 2 has a 1920s accent and a birthmark, and his cabin has a drawing of time travel beneath "
                   "a bald man with a birthmark. Fans link the bald man to Kraff, from the GTA Epsilon Program."),
           ("S08", "Francis Sinclair's birthmark resembles the Epsilon Program's Kraff birthmark.")], ["rdr2"],
          status="fan_theory", continuity="RDR"),
    claim("C19", "Dataminers found an unused Red Dead Redemption 2 boat texture listing ship names, including 'The Leonida'; "
          "TheGamer reported it in January 2026.",
          [("S12", "Dataminers have discovered an unused texture; a boat texture lists names meant for ships, including The Leonida "
                   "(shared by GameRoll_, credited to SonekaSpeedruns; 31 January 2026)."),
           ("S01", "GTA V's Florida became Leonida in GTA 6.")], ["rdr2"]),
    claim("C20", "In December 2025, Red Dead Redemption 2 players found a spider symbol carved into a telegraph pole; laid on the "
          "map, it points to eight spiderwebs, and the clues lead on to poles, Fort Wallace and guitars.",
          [("S06", "The wheels started turning in December, when players discovered a weird spider symbol carved into a pole; "
                   "placing that symbol on the map points to eight spiderwebs; the trail leads to Fort Wallace and guitars."),
           ("S11", "RDR2's Spider Dream Mystery, a puzzle involving spider webs; players found it in December 2025, more than seven "
                   "years after the game's release, and have not reached a conclusion.")], ["rdr2"]),
    claim("C21", "Former Rockstar QA tester Adam Butterworth said: 'Absolutely wild people have found this. I remember hearing "
          "about this and thinking it would never be discovered.'",
          [("S07", "Absolutely wild people have found this. I remember hearing about this and thinking it would never be "
                   "discovered. (Adam Butterworth, former Rockstar Games QA tester)"),
           ("S11", "Former Rockstar developer Adam Butterworth expressed surprise at the community's discovery.")], ["rdr2"]),
    claim("C22", "Some players think the Red Dead Redemption 2 webs tie to similar webs on GTA V's Mount Chiliad; PC Gamer called "
          "that a stretch and quoted a former developer saying some Easter eggs are put in just to mess with people.",
          [("S06", "Some players think the RDR2 webs are tied to similar webs on Mount Chiliad in GTA 5; the article calls this a "
                   "stretch: With all Easter eggs, sometimes you just put them in to mess with people.")], ["rdr2", "gta5"]),
    # ---- GTA VI
    claim("C23", "GTA VI's second trailer (May 2025) shows dollar bills carrying President Thaddeus Waxman, who led the country "
          "during Red Dead Redemption 2.",
          [("S04", "President Thaddeus Waxman's face and frowning moustache on the flying dollar bills; Waxman led the country "
                   "during RDR2's events (8 May 2025)."),
           ("S02", "Presidents on dollar bills shown in GTA 6's second trailer, including Thaddeus Waxman."),
           ("S01", "A president on the cash matching RDR presidents, spotted in pre-release material.")], ["gta6", "rdr2"]),
    claim("C24", "GTA VI launched on November 19, 2026.",
          [("S22", "Its first day, 19 November 2026; estimates through end of day November 19th worldwide.")], ["gta6"]),
    claim("C25", "In GTA VI, a western novel, 'The Cowboy's Prayer Is to Die Young', names Blackwater and Armadillo and describes "
          "the outlaw Flaco Hernandez's body being found at Cairn Lake, events and places from Red Dead.",
          [("S02", "Book, The Cowboy's Prayer Is to Die Young: describes Flaco Hernandez's body found at Cairn Lake and names "
                   "places like Blackwater and Armadillo."),
           ("S01", "A book in Brian's Marina references RDR1 and RDR2, including a gunslinger from RDR2, the locations Blackwater "
                   "and New Austin, and the demise of outlaw Flaco Hernandez."),
           ("S03", "A Western novel at Brian's Marina references RDR 2 events, including Flaco Hernandez's death.")],
          ["gta6"], spoiler="minor"),
    claim("C26", "Some cars in GTA VI carry New Austin licence plates; New Austin is Red Dead's version of Texas.",
          [("S01", "New Austin license plates on some GTA 6 cars. New Austin is Red Dead's version of Texas."),
           ("S02", "New Austin license plates on random vehicles around Leonida."),
           ("S03", "New Austin license plates: the strongest evidence that GTA and RDR share a universe, though the plates don't "
                   "confirm RDR's events happened in the same universe.")], ["gta6"], spoiler="minor"),
    claim("C27", "A 'Genuine Cowboy Hat' resembling Arthur Morgan's is for sale at a GTA VI yard sale in Port Gellhorn for $35.",
          [("S02", "Genuine Cowboy Hat: a yard sale on Orchard Avenue in southern Port Gellhorn, priced at $35; resembles Arthur "
                   "Morgan's hat."),
           ("S01", "A hat resembling Arthur Morgan's."),
           ("S03", "A Genuine Cowboy Hat for sale; a callback, not proof.")], ["gta6"], spoiler="minor"),
    claim("C28", "At a western-themed mini-golf course in GTA VI, a tiny cowboy figure that looks like Arthur Morgan rides a "
          "chihuahua; the street outside is Valentine Drive, after the Red Dead town.",
          [("S02", "Tiny Arthur Morgan on a Chihuahua at Frontier Adventure Golf in Waning Sands (Ride 'Em Chihuahua); Valentine "
                   "Drive outside, named after the RDR2 town of Valentine."),
           ("S01", "A western-themed mini-golf course with a small dog carrying a cowboy doll the author identifies as Arthur "
                   "Morgan.")], ["gta6"], spoiler="minor"),
    claim("C29", "GTA VI's gun shops sell Duke Arms ammunition, a brand adapted from Red Dead; the boxes carry the year 1853 in "
          "Roman numerals.",
          [("S02", "Duke Arms ammunition at Ammu-Nation stores across Leonida; the boxes show MDCCCLIII, or 1853."),
           ("S08", "GTA VI: the Duke Arms Company is adapted from Red Dead.")], ["gta6"], spoiler="minor"),
    claim("C30", "A GTA VI poster advertises the 'Rad Dads Redemption Tour', a play on Red Dead Redemption.",
          [("S02", "Rad Dads Redemption Tour poster outside Three Sheets Liquor in Key Lento, a play on Red Dead Redemption.")],
          ["gta6"], spoiler="minor"),
    claim("C31", "In December 2026, players reported a sign in GTA VI reading 'The spider infestation problem is mostly resolved', "
          "and linked it to Red Dead Redemption 2's spider mystery.",
          [("S11", "Players also reported a sign in Brian's lockup reading The spider infestation problem is mostly resolved; "
                   "xGarbett asked whether the Spider Web Mystery from RDR2 is now in GTA 6 (December 2026).")],
          ["gta6"], spoiler="minor"),
    # ---- the case against, and the theory
    claim("C32", "Red Dead Redemption 2 names real places such as New York and San Francisco, where GTA uses fictional cities.",
          [("S04", "A counterpoint: RDR2 often uses real places like New York and San Francisco, where GTA uses fictionalized "
                   "versions."),
           ("S03", "Continuity conflict: RDR 2 mentions New York City, which is Liberty City in GTA's universe.")], ["rdr2"]),
    claim("C33", "Kotaku notes the two series' lore doesn't line up, that Rockstar has retconned such things before, and concludes "
          "Rockstar is playing around with the idea rather than confirming it.",
          [("S01", "The lore of both franchises has discrepancies, and Rockstar has retconned such issues before; Rockstar is "
                   "playing around with that idea rather than confirming a shared universe. No Rockstar statement is quoted.")],
          ["gta6"]),
    claim("C34", "Rockstar has not officially confirmed that the two series share a universe.",
          [("S09", "There's no official confirmation from Rockstar Games that any narrative link exists."),
           ("S01", "None (no Rockstar statement) are quoted; all claims come from fans, discoveries or the author's analysis."),
           ("S03", "Final verdict: No, GTA 6 and Red Dead Redemption 2 do not share a universe; the references are simply easter "
                   "eggs.")], ["gta6", "rdr2"]),
    claim("C35", "A fan theory holds that GTA VI's Jason Duval descends from Arthur Morgan, based on face comparisons and a "
          "'Morgan revolver' in GTA VI.",
          [("S09", "Jason Duval may be a descendant of Arthur Morgan; side-by-side comparisons of their faces; a weapon called the "
                   "Morgan revolver in GTA 6, which fans read as a nod to Arthur."),
           ("S02", "The page speculates that Jason Duval may be related to Arthur Morgan, but states this has no confirmed "
                   "connection.")], ["gta6"], status="fan_theory", continuity="HD"),
    claim("C36", "Den of Geek points out that Rockstar reuses archetypes like the rugged outlaw, so a resemblance may be house "
          "style rather than a story link.",
          [("S09", "Rockstar reuses archetypes like rugged outlaws, so the resemblance may reflect its design style rather than a "
                   "story connection.")], ["gta6"]),
    claim("C37", "Inside GTA's world, Red Dead mostly appears as something people made: a book on a shelf, a film in the cinema, "
          "a T-shirt, a novel and a tour poster.",
          [("S05", "J. Marston wrote Red Dead, published by Spines Press, a book texture on shelves."),
           ("S08", "The Capolavoro movie features Red Dead Redemption footage; a John Marston T-shirt."),
           ("S02", "A western novel in a marina office; a Rad Dads Redemption Tour poster.")], ["gta5", "gta6"],
          status="interpretation", continuity="HD",
          notes="The episode's own reading of C07, C11, C13, C25 and C30, narrated as a reading. The New Austin plates (C26) "
                "are the exception and are narrated as such."),
]

# ---------------------------------------------------------------- visuals (same house style as episodes 2-4)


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


CARD = {"kind": "chapter_card"}
NO = "No people, no logos, no readable text."
WEST = "A dusty 1890s frontier landscape, golden low sun, sagebrush and red rock"
COAST = "A sun-bleached modern Southern California hillside neighbourhood"
TROPIC = "A humid modern subtropical Florida-like coast, palms and pastel buildings"

C = []

C.append(("ch01", "The Book on the Shelf", "Cold open (experiment: 20-25 s), with the spoiler warning.", 55, [
    ("A house above Los Santos. On the shelf, a blue book. Title: Red Dead. Author: J. Marston.", ["C07"],
     [ill(f"Quiet, intriguing, non-graphic. {COAST} at golden hour seen through big windows; in the foreground a modern "
          f"bookshelf with one faded blue hardback slightly pulled out, its spine blank. {NO}", "img_shelf", "zoom_in")]),
    ("Light spoilers ahead: GTA VI Easter eggs and Red Dead side content. No main-story spoilers.",
     [],
     [dict(card("rows", "SPOILER WARNING", rows=[["GTA VI", "Easter eggs only"], ["RED DEAD", "side content only"],
                                                ["MAIN STORIES", "no spoilers"]]), bg_of="img_shelf", look="hd_universe")]),
    ("Thirteen years later, GTA VI cars carry plates from a state that only exists in Red Dead.", ["C26"],
     [ill(f"Bright, playful, non-graphic. {TROPIC}; the rear of a parked pastel convertible with a blank, sun-faded licence "
          f"plate showing a tiny painted cactus and longhorn skull motif. {NO}", "img_plate", "zoom_in")]),
    ("One world? Here's every clue.", [],
     [reuse("img_shelf", "zoom_out")], {"pause_after": 0.6}),
]))

C.append(("ch02", "Borrowed Parts", "2004-2010: Red Dead Revolver, GTA IV, Red Dead Redemption and Undead Nightmare.", 100, [
    ("The trail starts small. Red Dead Revolver came out in 2004, and one of its chapters is called End of the Line. "
     "That's also the name of San Andreas's final mission.", ["C01"],
     [CARD, ill(f"Atmospheric, non-graphic. {WEST}; a lonely railroad track running to the horizon, ending at a wooden buffer "
                f"stop with a lantern. {NO}", "img_rails", "pan_right")]),
    ("Four years later, GTA IV had a TV show called Spittoon, built from Red Dead Revolver's own footage.", ["C02"],
     [ill("Retro, wry, non-graphic. A boxy 2000s television in a dim city apartment, its screen glowing with a blurry sunset "
          f"western scene of a horse and riders. {NO}", "img_tv", "zoom_in")]),
    ("Then, on May 18th, 2010, came Red Dead Redemption, set in 1911.", ["C03"],
     [ill(f"Epic, non-graphic. {WEST}; a wide desert valley with a small frontier town of wooden storefronts and a church "
          f"steeple, telegraph poles marching past. {NO}", "img_town", "pan_left")]),
    ("That October, its Undead Nightmare add-on sent players hunting Sasquatch. One of its achievements is called Six Years "
     "in the Making. San Andreas, and its Bigfoot rumours, had arrived six years earlier.", ["C04", "C05"],
     [ill("Moody, non-graphic. An old-west pine forest under a sickly green moon, huge shaggy footprints in mud beside a "
          f"hunting cabin with a lantern. {NO}", "img_footprints", "zoom_in"),
      dict(card("rows", "SIX YEARS", rows=[["2004", "San Andreas: the Bigfoot rumours"],
                                          ["2010", "Undead Nightmare: Six Years in the Making"]]),
           bg_of="img_footprints", look="frontier")], {"pause_after": 0.5}),
]))

C.append(("ch03", "J. Marston, Author", "GTA V and GTA Online (2013-2021): street names, a surname, a film, a shirt.", 230, [
    ("GTA V came out on September 17th, 2013, and that's when the references stopped being one-offs.", ["C06"],
     [CARD, ill(f"Wide, sunny, non-graphic. {COAST}: a sprawling hazy city below dry hills, a big sign-shaped silhouette on a "
                f"ridge left blank. {NO}", "img_ls", "pan_right")]),
    ("Back to that bookshelf. It's in Franklin's house in the Vinewood Hills: a blue hardback, Red Dead, by J. Marston.",
     ["C07"], [reuse("img_shelf", "zoom_in")]),
    ("Who is J. Marston? Many fans think it's Jack, the bookish son in Red Dead Redemption. Screen Rant even wondered if it "
     "might hint at a third game. That's a theory, not a fact.", ["C08"],
     [ill("Warm, nostalgic, non-graphic. A teenage boy's corner in an old farmhouse, seen from behind, reading by an oil lamp, "
          f"a stack of worn books and a notebook beside him. No face visible, no logos, no readable text.", "img_reader",
          "zoom_in")]),
    ("Out in the desert town of Sandy Shores, two streets are named Armadillo Avenue and Cholla Springs Avenue. Both are places "
     "in Red Dead.", ["C09"],
     [ill(f"Dusty, sunny, non-graphic. A run-down modern desert town of trailers and a gas station beside a dry lake, two blank "
          f"green street signs on one pole. {NO}", "img_sandy", "pan_left")]),
    ("Even a main character's name points west. Michael De Santa shares his surname with Captain De Santa, a villain from "
     "Red Dead Redemption.", ["C10"],
     [ill("Moody, non-graphic. An old Mexican-style army officer's cap and sabre on a dusty table beside a modern pair of "
          f"designer sunglasses and a golf glove. {NO}", "img_cap", "zoom_in")]),
    ("Go to the cinema in Los Santos and you can watch a film called Capolavoro. It opens on a clock tower from Red Dead's "
     "city of Blackwater, using Red Dead Redemption footage.", ["C11"],
     [ill("Cinematic, non-graphic. Rows of empty red velvet cinema seats in the dark facing a big screen that shows a sepia "
          f"frontier street with a clock tower. {NO}", "img_cinema", "zoom_in")]),
    ("And the Sasquatch hunter from Undead Nightmare is back, looking almost the same. He sends Franklin after one more "
     "Sasquatch. This time it's a man in a costume.", ["C12"],
     [ill(f"Wry, non-graphic. A foggy modern pine forest; a shaggy ape costume's empty head lies on the grass beside a hunting "
          f"rifle case. {NO}", "img_costume", "zoom_out")]),
    ("Online, the nods turned into merchandise. In 2021 a GTA Online player spotted people wearing a red John Marston "
     "T-shirt.", ["C13"],
     [ill(f"Bright, playful, non-graphic. {COAST} beach boardwalk; a red T-shirt with an abstract cowboy-hat silhouette on a "
          f"rental stand mannequin, bikes behind. {NO}", "img_shirt", "pan_right")]),
    ("And when you make a GTA Online character, you can pick John Marston as your dad. The GTA wiki calls that non-canon.",
     ["C14"],
     [dict(card("rows", "GTA V AND ONLINE", rows=[["THE BOOK", "Red Dead, by J. Marston"], ["THE STREETS", "Armadillo, Cholla Springs"],
                                                 ["THE FILM", "Capolavoro"], ["THE SHIRT", "John Marston"]]),
           bg_of="img_ls", look="hd_universe")], {"pause_after": 0.5}),
]))

C.append(("ch04", "Going the Other Way", "Red Dead Redemption 2 (2018): GTA names in the West, the spider webs.", 200, [
    ("The references run both ways. Red Dead Redemption 2 came out on October 26th, 2018, set in 1899.", ["C15"],
     [CARD, ill(f"Majestic, non-graphic. {WEST}, but greener: snowy mountains above a river valley at dawn, a covered-wagon "
                f"camp with campfire smoke. {NO}", "img_camp", "pan_right")]),
    ("When the gang's leader, Dutch, needs a fake name, he uses Aiden O'Malley. That's a character from GTA IV.", ["C16"],
     [ill("Shadowy, non-graphic. An 1890s hotel ledger on a wooden desk, a fountain pen mid-signature, the handwriting just "
          f"an illegible scrawl, a gas lamp. {NO}", "img_ledger", "zoom_in")]),
    ("Its serial killer is Edmund Lowry Jr. GTA IV's serial killer was Eddie Low.", ["C17"],
     [ill("Ominous, non-graphic. A foggy 1890s city alley at night with gas lamps, a single dropped bowler hat on wet "
          f"cobbles, nobody there. {NO}", "img_alley", "zoom_in"),
      dict(card("rows", "SAME NAMES", rows=[["GTA IV", "Aiden O'Malley · Eddie Low"],
                                           ["RED DEAD 2", "Dutch's alias · Edmund Lowry Jr."]]), bg_of="img_alley",
           look="frontier")]),
    ("Then there's Francis Sinclair, a stranger with a birthmark and a drawing of time travel in his cabin. Some fans link "
     "him to Kraff, the bald figure behind GTA's Epsilon Program. That's a theory too.", ["C18"],
     [ill("Mysterious, non-graphic. Inside a remote log cabin, a charcoal sketch pinned to the wall of swirling circles and a "
          f"bald head in profile, a telescope by the window. {NO}", "img_cabin", "zoom_in")]),
    ("Dataminers later found an unused boat texture in the game's files with a list of ship names. One of them is The Leonida, "
     "and Leonida is GTA VI's state.", ["C19"],
     [ill("Atmospheric, non-graphic. An 1890s steamboat moored at a misty river dock, its painted name board blank and weathered. "
          f"{NO}", "img_boat", "pan_left")]),
    ("And in December 2025, seven years after launch, players found a spider carved into a telegraph pole. Laid over the map, "
     "it pointed to eight spiderwebs, then to more poles, Fort Wallace, and guitars.", ["C20"],
     [ill(f"Eerie, non-graphic. {WEST} at dusk; a weathered telegraph pole with a small spider shape carved into the wood, a "
          f"dewy web between the crossbar and wire. {NO}", "img_pole", "zoom_in"),
      ill("Eerie, beautiful, non-graphic. A huge dewy spiderweb between two pine branches at night, catching moonlight, a few "
          f"feathers caught in it. {NO}", "img_web", "zoom_out")]),
    ("A former Rockstar tester, Adam Butterworth, said he never thought it would be discovered.", ["C21"],
     [reuse("img_web", "zoom_in")]),
    ("Some players think the webs connect to the ones on GTA V's Mount Chiliad. PC Gamer called that a stretch, and quoted a "
     "former developer: sometimes Easter eggs are just there to mess with people.", ["C22"],
     [ill("Mysterious, non-graphic. A lone mountain summit at night with a faint spiderweb pattern glowing on a rock face, a "
          f"cable car station far below. {NO}", "img_mountain", "pan_right")], {"pause_after": 0.5}),
]))

C.append(("ch05", "Leonida's Bookshelf", "GTA VI (2025-2026): the president, the novel, the plates, the hat, the spiders.", 240, [
    ("GTA VI kept the trail going before it was even out. In its second trailer, in May 2025, the dollar bills show "
     "Thaddeus Waxman, the president during Red Dead Redemption 2.", ["C23"],
     [CARD, ill("Lively, non-graphic. Paper bills fluttering through neon pink light, the portraits on them only vague engraved "
                f"ovals. {NO}", "img_bills", "zoom_in")]),
    ("The game launched on November 19th, 2026. The next day, Kotaku was already writing up Red Dead clues.", ["C24", "C33"],
     [ill(f"Bright, energetic, non-graphic. {TROPIC} at dusk: a causeway over turquoise water leading to a glittering "
          f"skyline. {NO}", "img_skyline", "pan_right")]),
    ("On a marina office shelf there's a western novel, The Cowboy's Prayer Is to Die Young. It names Blackwater and "
     "Armadillo, and it tells how the outlaw Flaco Hernandez was found dead at Cairn Lake. Flaco is a gunslinger from Red Dead 2.",
     ["C25"],
     [ill("Cosy, non-graphic. A cluttered seaside marina office, a bookshelf with a pulpy western paperback face-out, its cover "
          f"a painted desert sunset with no title. {NO}", "img_novel", "zoom_in")]),
    ("Then the plates. Some cars in GTA VI carry New Austin licence plates. New Austin is Red Dead's Texas. Beebom calls them "
     "the strongest evidence of all.", ["C26"],
     [reuse("img_plate", "zoom_out")]),
    ("At a yard sale in Port Gellhorn there's a Genuine Cowboy Hat for 35 dollars. It looks a lot like Arthur Morgan's.",
     ["C27"],
     [ill(f"Sunny, wry, non-graphic. {TROPIC} suburb; a folding table at a yard sale with a battered brown flat-brimmed cowboy "
          f"hat, an old lamp and a box of records, a handwritten price card with no readable text. {NO}", "img_hat", "zoom_in")]),
    ("At a western mini-golf course, a tiny cowboy who looks like Arthur rides a chihuahua. The street outside is Valentine "
     "Drive, named after a Red Dead town.", ["C28"],
     [ill("Kitsch, bright, non-graphic. A western-themed mini-golf hole with a fibreglass cactus and saloon front, a small toy "
          f"cowboy figure riding a toy chihuahua on the green. {NO}", "img_golf", "pan_left")]),
    ("Gun shops sell Duke Arms ammunition, a brand from Red Dead, and the boxes carry 1853 in Roman numerals. There's even a "
     "poster for the Rad Dads Redemption Tour.", ["C29", "C30"],
     [ill("Gritty, non-graphic. A modern shop counter with stacked vintage-style ammunition boxes printed with an old-west "
          f"eagle and blank Roman-numeral bands. {NO}", "img_ammo", "zoom_in")]),
    ("And in December, players spotted a sign: the spider infestation problem is mostly resolved. Red Dead's spider hunters "
     "noticed.", ["C31"],
     [reuse("img_web", "pan_right"),
      dict(card("rows", "GTA VI", rows=[["THE MONEY", "President Waxman"], ["THE NOVEL", "Blackwater, Armadillo"],
                                       ["THE PLATES", "New Austin"], ["THE SIGN", "spiders, mostly resolved"]]),
           bg_of="img_skyline", look="vice_city")], {"pause_after": 0.5}),
]))

C.append(("ch06", "The Case Against", "What doesn't fit: real cities, a book that is fiction, no word from Rockstar.", 125, [
    ("So, one world? Here's the problem. Red Dead Redemption 2 names real places, like New York and San Francisco. In GTA, "
     "New York is Liberty City.", ["C32"],
     [CARD, dict(card("compare", "THE SAME COAST?", reveal=True, cues=["New York", "Liberty City"]),
                 left={"label": "RED DEAD 2", "sub": "names New York", "image": "img_alley", "look": "frontier"},
                 right={"label": "GTA", "sub": "has Liberty City", "image": "img_skyline", "look": "hd_universe"})]),
    ("And look at what the clues actually are. A book. A film. A T-shirt. A novel. A tour poster. One reading is that, "
     "inside GTA's world, Red Dead is a story people tell, not history.", ["C37"],
     [reuse("img_cinema", "zoom_out"), reuse("img_novel", "pan_left")]),
    ("The licence plates are the one clue that doesn't fit that reading, and even Beebom says they don't prove the events "
     "happened.", ["C26"],
     [reuse("img_plate", "zoom_in")]),
    ("Kotaku points out that the two series' lore doesn't line up, and that Rockstar has retconned things before. Its verdict: "
     "Rockstar is playing with the idea.", ["C33"],
     [ill("Playful, non-graphic. A puppeteer's hands seen from above, holding strings attached to a tiny wooden cowboy and a "
          f"tiny wooden sports car on a stage. No faces, no logos, no readable text.", "img_puppet", "zoom_in")]),
    ("And Rockstar itself? It has never confirmed a shared universe.", ["C34"],
     [ill(f"Quiet, non-graphic. An empty press-conference podium with a microphone under a single spotlight, blank backdrop. "
          f"{NO}", "img_podium", "zoom_in")], {"pause_after": 0.5}),
]))

C.append(("ch07", "Same Blood?", "The bloodline theory, the counterpoint, and the verdict.", 85, [
    ("Which leaves the boldest theory. Some fans believe Jason, one of GTA VI's two leads, is descended from Arthur Morgan. "
     "They compare faces, and point to a Morgan revolver in the game.", ["C35"],
     [CARD, ill("Moody, non-graphic. An old sepia photograph of a cowboy seen from behind on a porch, lying on a modern car "
                f"dashboard in Florida sunlight. No face visible, no logos, no readable text.", "img_photo", "zoom_in")]),
    ("Den of Geek's counterpoint: Rockstar reuses the rugged outlaw type. A resemblance might just be house style.", ["C36"],
     [reuse("img_photo", "zoom_out")]),
    ("So here's where it stands in December 2026. More than twenty winks, in both directions. No confirmation.", ["C34"],
     [dict(card("timeline", "EVERY CLUE", reveal=True, cues=["twenty", "winks", "directions", "confirmation"]), id="v_clues",
           events=[{"year": 2004, "label": "END OF THE LINE", "sub": "Red Dead Revolver", "look": "frontier"},
                   {"year": 2013, "label": "J. MARSTON", "sub": "GTA V", "look": "hd_universe"},
                   {"year": 2018, "label": "AIDEN O'MALLEY", "sub": "Red Dead 2", "look": "frontier"},
                   {"year": 2026, "label": "NEW AUSTIN", "sub": "GTA VI", "look": "vice_city"}],
           reveal_from_empty=True, bg_of="img_town", look="neutral")]),
    ("Same world, or the same storytellers? Tell me which clue convinced you, in the comments.", [],
     [reuse("img_shelf", "zoom_in")], {"pause_after": 3.0}),
]))

SPEECH_WPS = 167 / 60
MAX_HOLD = 7.5
REFRAMES = ["zoom_to:0.3,0.4,0.5", "pan_left", "zoom_to:0.7,0.55,0.5", "zoom_out", "zoom_to:0.5,0.3,0.45", "pan_right"]


def engagement_pass(chs):
    """Same free pass as episodes 1-4: a long line gets a second, reframed shot of its own image (never a paid image)."""
    k = 0
    for _, _, _, _, segs in chs:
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
                s = next((v for v in reversed(visuals) if v.get("kind") in ("illustration", "reuse")), None)
                of = ((s["of"] if s["kind"] == "reuse" else s["id"]) if s
                      else next((v["bg_of"] for v in reversed(visuals) if v.get("bg_of")), None))
                if of is None:
                    break
                visuals.append(reuse(of, REFRAMES[k % len(REFRAMES)]))
                k += 1


engagement_pass(C)


def build():
    prod = load_production(os.path.join(EP, "production.json"))
    dos = {"topic": "Are GTA and Red Dead the same world? Every cross-reference, 2004-2026", "scope": prod["scope"],
           "research_status": f"Research pass by Claude (agent) on {TODAY} from WebFetch page summaries in that session, plus "
                              "three sources reused from episodes 3-4 for the same facts. Nothing checked in-game or by a human.",
           "thesis": prod["thesis"], "sources": SOURCES, "claims": CLAIMS,
           "open_questions": [
               "C34: Rockstar may comment after recording; the narration dates the status to December 2026.",
               "C01, C02, C05, C19, C30 and C31 each rest on one source or one source family; narrated as reported.",
               "C25-C31 locations come from fan guides and press in the weeks after GTA VI's launch, not checked in-game.",
               "Game Rant (S15) says a GTA V Pisswasser ad uses Red Dead 2 footage while the GTA wiki (S08) describes GTA IV's "
               "Pisswasser ads; the conflict is unresolved, so the ads are left out."]}
    rep = validate_dossier(dos, prod)
    outline = {"title": prod["title"], "chapters": [
        {"id": cid, "title": t, "purpose": p, "target_words": tw,
         "claim_ids": sorted({c for sg in segs for c in sg[1]}, key=lambda x: int(x[1:]))} for cid, t, p, tw, segs in C]}
    chapters, results = [], []
    for (cid, t, p, tw, segs), och in zip(C, outline["chapters"]):
        ch = {"chapter_id": cid, "summary": p,
              "segments": [{"narration": sg[0], "claim_ids": sg[1], "visuals": sg[2], **(sg[3] if len(sg) > 3 else {})}
                           for sg in segs]}
        results.append({"chapter": cid, **validate_chapter(ch, och, dos, chapters)})
        chapters.append(ch)
    orep = validate_outline(outline, dos, word_budget(prod["target_minutes"]))
    return prod, dos, rep, outline, chapters, results, orep, outline_dependencies(outline, rep["readiness"])


if __name__ == "__main__":
    prod, dos, rep, outline, chapters, results, orep, deps = build()
    print("dossier:", rep["passed"], rep["readiness_counts"], "escalate:", rep["escalate"], rep["errors"][:20])
    print("outline:", orep["passed"], orep["errors"], orep["warnings"])
    for r in results:
        print(r["chapter"], r["words"], "OK" if r["passed"] else r["errors"], r["warnings"][:4])
    unused = {c["id"] for c in CLAIMS} - {c for o in outline["chapters"] for c in o["claim_ids"]}
    print("unused claims:", sorted(unused), "omit:", [o for d in deps for o in d["omit"]])
    words = sum(r["words"] for r in results)
    print("words", words, "opening", results[0]["words"], "~min", round(words / 167, 1))
    ok = rep["passed"] and not rep["escalate"] and orep["passed"] and all(r["passed"] for r in results)
    json.dump(dos, open(os.path.join(EP, "research.json"), "w"), indent=2, ensure_ascii=False)
    if not ok:
        print("NOT written: a check failed")
        sys.exit(1)
    script = assemble_script(prod, outline, chapters)
    script["status"] = f"Agent draft {TODAY}; approvals recorded only when every free check passes"
    json.dump(script, open(os.path.join(EP, "script.json"), "w"), indent=2, ensure_ascii=False)
    json.dump({"status": f"Agent outline {TODAY}", "chapters": outline["chapters"]},
              open(os.path.join(EP, "outline.json"), "w"), indent=2, ensure_ascii=False)
    with open(os.path.join(EP, "SOURCES.md"), "w") as f:
        f.write(sources_markdown(prod, script, dos))
    print(len(script["scenes"]), "scenes written")
