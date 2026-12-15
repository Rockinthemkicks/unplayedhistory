"""Episode 4 builder: "The Hunt for GTA's Bigfoot" (player-made myths, San Andreas to GTA VI).
Writes research.json, outline.json, script.json and SOURCES.md (offline, free).

Research: Claude (agent), 2026-12-15. Evidence passages are condensed from what the WebFetch summaries of
each page returned in that session (paraphrase mixed with the page's own words), or search-result titles where marked.
Experiment (channel/playbook.md, 2026-12-15): 20-25 s cold open. Everything else follows the house style.
Run from the repo root: python3 episodes/gaming/hunt-for-gtas-bigfoot/draft/build.py"""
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
TODAY = "2026-12-15"

SOURCES = []


def src(sid, family, title, url, published="not stated", how="Fetched by Claude (WebFetch summary)"):
    SOURCES.append({"id": sid, "type": {"community": "community"}.get(family, "secondary"), "family": family,
                    "title": title, "url": url, "accessed": TODAY, "verified": False, "read_by_assistant": TODAY,
                    "notes": f"{how} on {TODAY}. Published {published}. Title may be abbreviated. Not checked by a human."})


src("S01", "press", "Kotaku - article on San Andreas's Bigfoot myth-hunting era (Zack Zwiezen)",
    "https://kotaku.com/remember-when-everyone-was-convinced-gta-san-andreas-w-1847965080", "2021-10-29")
src("S02", "encyclopedia", "Revenant Journal - Virtual Cities, Bigfoot and Eggs: Myth-Hunting as Hypermodern Folklore (Andrea Andiloro)",
    "https://www.revenantjournal.com/contents/virtual-cities-bigfoot-and-eggs-myth-hunting-as-hypermodern-folklore-in-the-grand-theft-auto-series/",
    "pp. 231-246, year not on the page")
src("S03", "press", "Power Action - Bigfoot Sightings ... in Video Games? (Andy Smith)",
    "https://poweraction.substack.com/p/bigfoot-sightings-in-video-games")
src("S04", "fan_wiki", "GTA Myths Wiki - Bigfoot (GTA San Andreas)", "https://gta-myths.fandom.com/wiki/Bigfoot_(GTA_San_Andreas)")
src("S05", "press", "GTA BOOM - Former Lead Developer Explains Truth Behind GTA San Andreas Bigfoot Myth",
    "https://www.gtaboom.com/former-lead-developer-explains-truth-behind-gta-san-andreas-bigfoot-myth-2d3a", "2024-10-13")
src("S06", "press", "eGamers.io - Bigfoot, Ratman and a mural on Mount Chiliad: the long history of GTA's oddest myths",
    "https://egamers.io/?p=129100", "2026-11-13")
src("S07", "press", "Kotaku - GTA San Andreas crash planes and ghost cars explained",
    "https://kotaku.com/gta-san-andreas-crash-planes-ghost-cars-myths-explained-1851385673", "2024-04-03")
src("S08", "press", "NME - Grand Theft Auto: San Andreas dev debunks in-game mysteries",
    "https://www.nme.com/news/grand-theft-auto-san-andreas-dev-debunks-in-game-mysteries-3613783", "April 2024")
src("S09", "fan_wiki", "gta.wiki - Bigfoot", "https://gta.wiki/w/Bigfoot")
src("S10", "press", "Engadget - Video: Liberty City has a heart",
    "https://www.engadget.com/2008-04-30-video-liberty-city-has-a-heart.html", "2008-04-30")
src("S11", "fan_wiki", "gta.wiki - Statue of Happiness", "https://gta.wiki/w/Statue_of_Happiness")
src("S12", "press", "GTA BOOM - GTA 6 is hiding a 36-card Batman parody called The Legends of Ratface",
    "https://www.gtaboom.com/gta-6-is-hiding-a-36-card-batman-parody-called-the-legends-of-ratface-634d", "2026-12-10")
src("S13", "press", "GamesRadar+ - GTA 5 sleuth finally has an explanation for this 12-year-old Easter egg",
    "https://www.gamesradar.com/games/grand-theft-auto/gta-5-sleuth-finally-has-an-explanation-for-this-12-year-old-easter-egg-and-it-turns-out-it-has-roots-in-a-gta-4-urban-myth",
    "2025-08-18")
src("S14", "press", "CBR - Red Dead Redemption's Bigfoot mission", "https://www.cbr.com/red-dead-bigfoot-mission-tragic-side-quest/",
    "2020-04-16")
src("S15", "press", "Game Informer - Holy Crap, Is That A Yeti In Red Dead Redemption?",
    "https://gameinformer.com/b/news/archive/2010/10/22/holy-crap-is-that-a-yeti-in-red-dead-redemption.aspx", "2010-10-22",
    "Search-result title and URL only, read by Claude")
src("S16", "fan_wiki", "GTABase - The Last One", "https://gtabase.com/grand-theft-auto-v/strangers/the-last-one")
src("S17", "press", "GamesRadar+ - Bigfoot finally discovered as playable in GTA 5 Easter Egg",
    "https://www.gamesradar.com/bigfoot-discovered-playable-gta-5-easter-egg", "2015-09-24")
src("S18", "press", "Kotaku - GTA V Players Find Cool New Bigfoot Secret",
    "https://kotaku.com/gta-v-players-find-cool-new-bigfoot-secret-1732650366", "2015-09-23")
src("S19", "press", "Kotaku - The Incredible Saga of GTA V's Bigfoot Mystery (Patricia Hernandez)",
    "https://kotaku.com/the-incredible-saga-of-gta-vs-bigfoot-peyote-mystery-1782671057", "2016-06-27")
src("S20", "press", "BGR - The Best Grand Theft Auto Easter Egg Of All-Time Was Just Discovered",
    "https://www.bgr.com/tech/grand-theft-auto-v-easter-egg-teen-wolf-bigfoot/", "2016-06-29")
src("S21", "press", "TechSpot - Rockstar is revealing the secrets of Mt. Chiliad in new GTA Online DLC",
    "https://www.techspot.com/news/72212-rockstar-revealing-secrets-mt-cilliad-new-gta-online.html", "2017-12-07")
src("S22", "fan_wiki", "gta.wiki - Mount Chiliad Mystery", "https://gta.wiki/w/Mount_Chiliad_Mystery")
src("S23", "press", "PC Gamer - GTA 5's UFO hunters: a community in turmoil",
    "https://pcgamer.com/gta-5s-ufo-hunters-a-community-in-turmoil", "2016-02-02")
src("S24", "press", "Xbox Wire - Grand Theft Auto Online: The Doomsday Heist",
    "https://news.xbox.com/en-us/2017/12/13/grand-theft-auto-online-doomsday-heist-xbox-one/", "2017-12-13")
src("S25", "press", "Kotaku - GTA Online's Doomsday Heists let players enter Mount Chiliad",
    "https://kotaku.com/gta-onlines-doomsday-heists-let-players-enter-mount-chi-1821083451", "2017-12-07")
src("S26", "press", "Screen Rant - GTA 5 Mount Chiliad mystery solved", "https://screenrant.com/gta-5-mount-chiliad-mystery-solved/",
    "2025-08-14")
src("S27", "press", "GAMINGbible - GTA 5 Mount Chiliad mystery solved after 12 years",
    "https://www.gamingbible.com/news/gta-5-mount-chiliad-mystery-solved-12-years-947981-20250814", "2025-08-17")
src("S28", "press", "Kotaku - Why Rockstar Games Includes Bigfoot And UFOs To Find In Its Big Open-World Games (Zack Zwiezen)",
    "https://kotaku.com/why-rockstar-games-includes-bigfoot-and-ufos-to-find-in-its-big-open-world-games-we-love-that-stuff-2000758423",
    "2026-11-19")
src("S29", "press", "Kotaku - I Just Spent Hours Lost In The Swamp Pursuing GTA 6's Wacky Conspiracy Theories (Rebekah Valentine)",
    "https://kotaku.com/forget-crime-i-just-spent-hours-lost-in-the-swamp-pursuing-gta-6s-wacky-conspiracy-theories-2001001895",
    "2026-11-30")
src("S30", "press", "Gamer Guides - Search for the Skunk Ape walkthrough",
    "https://www.gamerguides.com/grand-theft-auto-vi/guide/side-activities/skunk-ape/search-for-the-skunk-ape-walkthrough")
src("S31", "press", "GTA-Zone - GTA 6 Easter Eggs", "https://gta-zone.com/news/gta-6-easter-eggs/", "2026-11-19")
src("S32", "press", "GameSpot - The Gliding Man Is One Of GTA 6's Biggest Mysteries, And No One's Solved It Yet (Jason Rodriguez)",
    "https://www.gamespot.com/articles/gta-6-gliding-man-firewatch-towers-lummox-county/", "2026-12-09")
src("S33", "press", "GAMINGbible - I spent two days in GTA 6 hunting The Gliding Man (Sam Cawley)",
    "https://www.gamingbible.com/news/gta-6-the-gliding-man-392636-20261208", "2026-12-08")
src("S34", "fan_wiki", "gta6.house - GTA 6 Gliding Man mystery: shed code and every clue",
    "https://gta6.house/guides/gta-6-gliding-man-mystery-shed-code", "2026-12-13")
src("S35", "fan_wiki", "gtascoop - GTA 6 Gliding Man Mystery: Fire Tower Logbooks Explained",
    "https://gtascoop.com/guides/gta-6-gliding-man/", "2026-11-29")
src("S36", "fan_wiki", "grandtheftautowiki.com - GTA 6 Secrets and Mysteries: 19 Cases, Solved and Still Open",
    "https://grandtheftautowiki.com/articles/gta-6-secrets-mysteries", "checked 2026-12-10, re-searched 2026-12-13")
src("S37", "press", "geekradar - GTA VI's Gliding Man mystery starts with three logbooks and a burned tower",
    "https://geekradar.co/article/gta-vi-gliding-man-mount-kalaga-tower-logbooks", "2026-12-09")


def claim(id, text, evidence, games=(), status="real_world_fact", continuity=None, spoiler="none", notes=None):
    c = {"id": id, "text": text, "status": status, "games": list(games),
         "source_ids": list(dict.fromkeys(s for s, _ in evidence)), "spoiler": spoiler, "continuity": continuity,
         "evidence": [{"source_id": s, "status": "matched", "passage": p, "accessed": TODAY} for s, p in evidence]}
    if notes:
        c["notes"] = notes
    return c


CLAIMS = [
    claim("C01", "GTA: San Andreas came out in 2004, and soon after release players were saying a Sasquatch lived in its "
          "wilderness, around Mount Chiliad and Back O' Beyond.",
          [("S03", "Supposedly, you could find a Sasquatch roaming the hills of somewhere like Mount Chiliad. The rumor "
                   "started, really, right after the game's release."),
           ("S04", "The myth was discussed since the game was released in 2004; the page names the Mount Chiliad Natural "
                   "Arch, the Shady Cabin area and Back O' Beyond."),
           ("S09", "Bigfoot rumors in Back o Beyond began within four days of release.")], ["gtasa"],
          notes="The journal article ties the rumour's spread to the later Hot Coffee scandal; narrated only as 'soon after'."),
    claim("C02", "Doctored screenshots and footage, and Bigfoot mods, were passed off as sightings.",
          [("S03", "Then, the doctored footage and screenshots, like the above, started to show up."),
           ("S04", "Modders took notice and began to cash in on the hype, offering up Bigfoot mods for gamers to use to fool "
                   "their friends."),
           ("S02", "Most of these clips were in fact hoaxes produced by modders inspired by the rumours")], ["gtasa"]),
    claim("C03", "In 2005 Rockstar co-founder Terry Donovan told the magazine Electronic Gaming Monthly: 'There is no Bigfoot, "
          "just like in real life.'",
          [("S02", "there is no Bigfoot, just like in real life (Terry Donovan, citing EGM 2005: 105)"),
           ("S03", "Rockstar statement (2005): co-founder Terry Donovan said, There is no Bigfoot, just like in real life."),
           ("S04", "The page quotes Terry Donovan from a 2005 interview: There is no Bigfoot, just like in real life.")],
          ["gtasa"]),
    claim("C04", "A longer version of the quote, ending 'but there is something in the woods', circulated among myth hunters as "
          "evidence. Kotaku found the ending had been added by someone else.",
          [("S01", "The article says that isn't what he said. Someone added the ending, and it spread among myth hunters as "
                   "evidence that something was out there."),
           ("S02", "but there is something in the woods (an unverified version of Donovan's quote, per Zwiezen 2021)"),
           ("S06", "The quote was later doctored to add a line suggesting otherwise.")], ["gtasa"]),
    claim("C05", "Around 2010, YouTube 'myth hunt' videos looked for Bigfoot, ghosts and aliens in San Andreas; many used the "
          "X-Files theme, green text on black and screenshots rather than gameplay.",
          [("S01", "Around 2010, YouTube myth hunt videos claimed to find Bigfoot, ghosts, aliens... Many videos used the "
                   "X-Files theme, green text on a black background... many used screenshots instead.")], ["gtasa"]),
    claim("C06", "In April 2024 Obbe Vermeij, a former Rockstar North technical director, explained two real oddities: empty "
          "'ghost cars' spawned on steep slopes and rolled; small planes' obstacle checks missed thin things like trees.",
          [("S07", "Vermeij confirmed that ghost cars result from cars spawning on steep hills and rolling down. Tall, thin "
                   "objects like trees and power poles were sometimes missed, so planes flew into them."),
           ("S08", "The car generator sometimes placed vehicles on steep slopes, where gravity overpowered their brakes. Thin "
                   "objects like trees can be missed. Posted on X on April 2, 2024."),
           ("S05", "Obbe Vermeij, Rockstar North's technical director")], ["gtasa"]),
    claim("C07", "No genuine Bigfoot model or texture has been found in San Andreas's files.",
          [("S06", "No genuine Bigfoot model or texture has been found in the PC files."),
           ("S03", "thorough examinations of the game's backend have turned up nothing Bigfooty.")], ["gtasa"]),
    claim("C08", "San Andreas's Bigfoot was created by the players looking for him.",
          [("S02", "Most of these clips were in fact hoaxes produced by modders inspired by the rumours"),
           ("S06", "No genuine Bigfoot model or texture has been found in the PC files."),
           ("S04", "Widely credited as kick starting the discussion of myths in the GTA series.")],
          ["gtasa"], status="interpretation", continuity="3D"),
    # GTA IV
    claim("C10", "GTA IV launched in April 2008. Inside its Statue of Happiness is a giant beating heart held by chains; "
          "Engadget posted a video of it on April 30, 2008.",
          [("S10", "A giant, bloody pumping heart that's held in place by a few chains. Dated April 30, 2008."),
           ("S11", "a giant realistic human heart chained to the interior walls of the statue"),
           ("S12", "GTA IV's April 2008 launch")], ["gta4"]),
    claim("C11", "A door at the statue is marked 'No hidden content this way'.",
          [("S11", "a door marked with two plaques reading NO HIDDEN CONTENT THIS WAY")], ["gta4"]),
    claim("C12", "Within weeks of GTA IV's release, forum threads described the Ratman, a half-man, half-rat creature in the "
          "subway; the cited evidence was orange puddles and squeaks in the tunnels.",
          [("S06", "Forum threads appeared within weeks of release. Orange puddles near the subway and squeaks in the tunnels "
                   "were reported."),
           ("S12", "Ratman began as a rumor within weeks of GTA IV's April 2008 launch, about a half-man, half-rat creature in "
                   "Liberty City's subway tunnels."),
           ("S02", "Ratman, a rat-human hybrid, allegedly found in the subway system of Liberty City")], ["gta4"]),
    claim("C13", "Nobody has found a Ratman model or script in GTA IV's files.",
          [("S12", "Nobody has ever found a Ratman model or script in the game's files."),
           ("S06", "Ratman was never conclusively found in the game or its data.")], ["gta4"]),
    claim("C14", "In August 2025 GamesRadar+ reported that YouTuber Gator Keys had tracked down a faint laugh in GTA V's "
          "sewers, with an audio file named as a hobo laugh, and read it as a nod to the Ratman.",
          [("S13", "A creepy, barely audible laugh in the GTA 5 sewers under downtown Los Santos. YouTuber Gator Keys tracked it "
                   "down. The audio file is titled H=hobo laugh. It nods to the Ratman.")], ["gta5"]),
    # Rockstar plays along
    claim("C20", "In Red Dead Redemption: Undead Nightmare (October 2010), an old frontiersman sends the player after "
          "Sasquatch, claiming they ate a little girl. They run rather than fight back.",
          [("S14", "An old frontiersman warns John that Sasquatch are dangerous: down in Manzanita Post, they ate a little "
                   "girl. John hunts them, and they run instead of fighting back."),
           ("S15", "Headline dated 2010/10/22: Holy crap, is that a yeti in Red Dead Redemption?"),
           ("S06", "Rockstar later played along in Red Dead Redemption's Undead Nightmare and GTA 5.")], spoiler="minor"),
    claim("C21", "The last Sasquatch is found mourning under a tree and explains its kind only ate berries and mushrooms and "
          "that its family has been killed.",
          [("S14", "One more Sasquatch appears under a tree, mourning, explaining that its kind only ate berries and "
                   "mushrooms and that its family and species have been killed.")], spoiler="minor"),
    claim("C22", "In GTA V (2013), a mission unlocked at 100% completion has a hunter send Franklin after a Sasquatch, which "
          "turns out to be a man in a costume.",
          [("S16", "Unlocked after achieving 100% completion. Franklin pulls off its head and finds a man in a costume."),
           ("S02", "in the latter case it turns out to be nothing more than a human in a costume (GTAV)"),
           ("S06", "GTA 5, 2013")], ["gta5"], spoiler="minor"),
    # golden peyote
    claim("C23", "In September 2015 a new GTA V achievement read 'You unlocked all animals for use in Director Mode... or did "
          "you?'. A Reddit user found leftover coordinates in the files and a hidden gold peyote that turns the player into "
          "Bigfoot.",
          [("S17", "You unlocked all animals for use in Director Mode... or did you? rkRusty reported a hidden gold peyote "
                   "plant in GTA 5 that turns the player into Bigfoot when eaten, using leftover coordinates."),
           ("S18", "Published September 23, 2015. rkRusty found unaccounted peyote coordinates in the game files.")],
          ["gta5"]),
    claim("C24", "The golden peyotes grew at seven locations, only in foggy or snowy weather, early in the morning, each on its "
          "own day of the week.",
          [("S19", "Each later peyote had to be eaten in foggy or snowy weather between 5:30 and 8:00 AM on its assigned day. "
                   "Players worked out the seven locations and their order."),
           ("S09", "golden plants appear in snowy or foggy weather; eating them in order... leads to a fight with a Beast")],
          ["gta5"]),
    claim("C25", "The trail led to a second hunt: as Bigfoot, the player roars, listens for an answering roar and follows a "
          "beast. In June 2016 Louis C. LeBlond was the first to kill it; he said over 30 people worked on the mystery and "
          "that the beast references Teen Wolf.",
          [("S19", "Players used Bigfoot's roar to make the beast respond. LeBlond was the first to kill it. LeBlond said more "
                   "than 30 people worked on it. The beast directly references Teen Wolf. Published June 27, 2016."),
           ("S20", "LeBlond was the first to successfully hunt down and kill the beast. June 29, 2016."),
           ("S09", "leads to a fight with a Beast, which unlocks Sasquatch and Beast in Director Mode")], ["gta5"]),
    # Chiliad
    claim("C30", "A mural in the cable car station atop GTA V's Mount Chiliad shows the mountain with an eye-like shape and "
          "lightning above, and a UFO, a cracked egg and a man with a jetpack.",
          [("S21", "A mysterious mural is in the cable car station on Mount Chiliad. A UFO, a cracked egg, a man with a "
                   "jetpack, and either another glowing UFO or an all-seeing eye at the peak."),
           ("S22", "The mural is on a wall of the tramway terminal atop Mount Chiliad. It shows the mountain, five X marks, an "
                   "eye-shaped spaceship, and lightning."),
           ("S06", "A mural on the summit shows an eye, lightning, and symbols including a UFO, an egg, and a figure with a "
                   "jetpack.")], ["gta5"]),
    claim("C31", "The subreddit r/ChiliadMystery existed within about a week of GTA V's 2013 launch.",
          [("S06", "The myths wiki covered it three days after launch, and r/ChiliadMystery followed four days later.")],
          ["gta5"]),
    claim("C32", "After 100% completion, a UFO can be seen over Mount Chiliad at 3 a.m. in stormy weather.",
          [("S22", "Mount Chiliad: visible only at 03:00 in stormy weather. All three require 100% completion."),
           ("S06", "a UFO appearing at 3:00 AM"), ("S23", "hidden UFOs, one of which appears only at 100% completion")],
          ["gta5"], spoiler="minor"),
    claim("C33", "In February 2016 PC Gamer reported the community's mood was souring and quoted a member: 'we've made "
          "absolutely no progress since the fourth UFO was discovered.'",
          [("S23", "But the mood in the community is beginning to sour. We've made absolutely no progress since the fourth UFO "
                   "was discovered. Published 2 February 2016.")], ["gta5"]),
    claim("C34", "In December 2017 GTA Online's Doomsday Heist took players inside Mount Chiliad, to a hidden missile "
          "facility, and added a working jetpack.",
          [("S06", "The 2017 Doomsday update added a facility inside the mountain and a working jetpack, the Thruster."),
           ("S24", "the long-awaited madness of the Mammoth Thruster personal jetpack. December 13, 2017."),
           ("S25", "to the inner depths of Mount Chiliad in an epic new online adventure"),
           ("S22", "That update revealed a missile launch facility inside Mount Chiliad")], ["gtao"]),
    claim("C35", "In August 2025 YouTuber Gator Keys argued the mural simply points players to the game's UFOs. The reports "
          "read for this episode cite no confirmation from Rockstar.",
          [("S26", "The mural is an instruction; its pictographs point players toward the hidden UFOs. The page doesn't say "
                   "whether Rockstar has confirmed this."),
           ("S27", "the mural itself is seemingly just a cheeky reference to the event that will occur at 100% completion"),
           ("S22", "The page describes the mystery as solved, with the three UFOs as the answer.")], ["gta5"]),
    claim("C36", "Ben Hinchliffe, a former Rockstar Leeds programmer, said Easter eggs were sometimes added 'to mess with "
          "people'.",
          [("S22", "Former Rockstar Leeds programmer Ben Hinchliffe said Easter eggs were sometimes added to mess with people.")]),
    # GTA VI
    claim("C40", "GTA VI (released November 2026) has a side quest about the Skunk Ape, Florida's swamp cryptid: a man named "
          "Kirk posts fliers and sends the player to find effigies in the swamp.",
          [("S30", "find fliers posted by a man named Kirk about the Skunk Ape; chase it through the swamp until you find an "
                   "effigy"),
           ("S29", "I'm hunting Skunk Ape... out here on behalf of Kirk. Kirk wanted three effigies found. Nov 30, 2026."),
           ("S31", "Leonida's Bigfoot is the Skunk Ape, Florida's own swamp cryptid"),
           ("S36", "Bigfoot (Skunk Ape): filmed a figure in the swamp near Hamlet on launch day. It was a full quest.")],
          ["gta6"], spoiler="minor"),
    claim("C41", "Rob Nelson of Rockstar North told Kotaku in November 2026 why the team includes such things: 'We love it', and "
          "'You never know whether it's real paranormal stuff or it's phony paranormal stuff.'",
          [("S28", "Rob Nelson, Rockstar North's head of production: We love it. You never know whether it's real paranormal "
                   "stuff or it's phony paranormal stuff. Is it really Bigfoot? Published November 19, 2026."),
           ("S31", "The Kotaku source is quoted on why Rockstar adds Bigfoot: Is it really Bigfoot?")], ["gta6"]),
    claim("C42", "Nelson also said he hopes there will be things in GTA VI 'for people to be finding for a long time to come'.",
          [("S28", "hopefully in GTA 6 there will be stuff for people to be finding for a long time to come")], ["gta6"]),
    claim("C43", "The Gliding Man mystery centres on four fire lookout towers in GTA VI's Mount Kalaga National Park, one of "
          "them burned.",
          [("S32", "takes place in Lummox County, specifically in Mount Kalaga National Park; a fire destroyed Moreau Tower"),
           ("S37", "Four sites are listed: Kalaga, Switchback, Stone Hills, and Moreau. Moreau has a charred site."),
           ("S34", "Moreau Tower was set on fire")], ["gta6"], spoiler="minor"),
    claim("C44", "The towers' logbooks begin with routine notes, then describe strange lights and a figure, with sketches, and "
          "ask who the Gliding Man is.",
          [("S35", "the logs begin with routine weather and visibility notes; later entries ask who is the Gliding Man? The "
                   "Stone Hills book has a sketch of a tall figure."),
           ("S34", "Later pages repeat who is the gliding man and smoke; strange lights at Moreau Tower"),
           ("S33", "At each location, you'll find a logbook; multiple references and even drawings of The Gliding Man.")],
          ["gta6"], spoiler="minor"),
    claim("C45", "The logs end on June 16 with the fire and an evacuation; the log never says who ordered it.",
          [("S34", "By 3:05 AM, they are ordering an evacuation. The log never says who they are."),
           ("S32", "a fire destroyed Moreau Tower on June 16"),
           ("S37", "June 16 is the date the Stone Hills entries give for the fire at Moreau")], ["gta6"], spoiler="minor"),
    claim("C46", "Some players' theory is that the Gliding Man is tied to the game's UFO: static on the burned tower's radio is "
          "said to match the static in an abandoned car from the alien quest.",
          [("S34", "The page says it matches the static from the alien quest's abandoned car. The page calls its theory "
                   "speculation.")], ["gta6"], status="fan_theory", continuity="HD", spoiler="minor"),
    claim("C47", "By mid-December 2026 no confirmed sighting of the Gliding Man had been shown, and the mystery was reported as "
          "unsolved.",
          [("S36", "Nobody has made the Gliding Man appear. Re-search on December 13 found no new solutions."),
           ("S32", "there's one particular mystery that's yet to be solved. December 9, 2026."),
           ("S37", "The trail has yet to produce a confirmed sighting.")], ["gta6"], spoiler="minor"),
    claim("C50", "Across the series, player-made myths were denied, then joked about, then built into the games.",
          [("S06", "Rockstar later played along in Red Dead Redemption's Undead Nightmare and GTA 5."),
           ("S02", "The developer initially tried to dispel these reports."),
           ("S09", "GTA V: The Last One; Golden Peyote; GTA Online: the player turns into Sasquatch")],
          status="interpretation", continuity="HD"),
]


# ---------------------------------------------------------------- visuals (same house style as episodes 2-3)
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
WOODS = "A foggy early-1990s California redwood forest at dusk, dusty golden haze"

C = []

C.append(("ch01", "Nobody Was There", "Cold open (experiment: 20-25 s), with the GTA VI spoiler warning.", 62, [
    ("In 2004, players went into the woods of a video game, looking for Bigfoot.", ["C01"],
     [ill(f"Eerie, non-graphic. {WOODS}; a dirt trail disappears between huge trunks and a vague, tall, shaggy shape may or may "
          f"not stand in the mist far away. {NO}", "img_woods", "zoom_in")]),
    ("Quick warning: light spoilers ahead for GTA VI's side secrets, none for its story.", [],
     [dict(card("rows", "SPOILER WARNING", rows=[["GTA VI", "side secrets only"], ["MAIN STORY", "no spoilers"]]),
           bg_of="img_woods", look="san_andreas")]),
    ("He wasn't there. The game's makers said so. People kept looking anyway.", ["C03", "C05"],
     [ill(f"Moody, non-graphic. {WOODS}: an empty clearing lit by a single flashlight lying on the ground, fog rolling past. "
          f"{NO}", "img_clearing", "zoom_out")]),
    ("Twenty-two years on, the newest game has a Bigfoot hunt of its own, and a figure nobody can find.", ["C40", "C47"],
     [ill("Eerie, non-graphic. A tall wooden fire lookout tower above a misty pine forest at night, a faint strange light "
          f"behind the clouds. {NO}", "img_tower", "zoom_in")], {"pause_after": 0.6}),
]))

C.append(("ch02", "Something in the Woods", "San Andreas, 2004-2024: the rumour, the hoaxes, the doctored quote, the causes.", 225, [
    ("San Andreas had a whole countryside to get lost in. Soon after release, players were swapping stories of a "
     "Sasquatch around Mount Chiliad, and in a stretch of forest called Back O' Beyond.", ["C01"],
     [CARD, ill("Wide, atmospheric, non-graphic. A lone flat-topped mountain over dusty farmland and dark forest at sunset, an "
                f"empty two-lane road leading to it. {NO}", "img_mountain", "pan_right"),
      ill(f"Nostalgic, non-graphic. A mid-2000s teenager's bedroom desk at night: a small boxy television showing a blurry "
          f"green forest, a game controller, a hand-drawn map with circles. {NO}", "img_bedroom", "zoom_in")]),
    ("Then came the proof: doctored screenshots, doctored footage, and mods that dropped a Bigfoot into the game so you "
     "could fool your friends.", ["C02"],
     [ill("Playful, mysterious, non-graphic. A corkboard covered in blurry instant photos of dark trees with smudgy shapes, red "
          f"string, push pins. {NO}", "img_corkboard", "zoom_in"),
      ill("Quirky, non-graphic. An old beige computer showing an abstract wireframe of a shaggy ape-like costume being pasted "
          f"into a forest picture. {NO}", "img_hoax_pc", "zoom_out")]),
    ("In 2005, Rockstar co-founder Terry Donovan gave a magazine a straight answer. There is no Bigfoot, just like in real "
     "life.", ["C03"],
     [ill(f"Quiet, non-graphic. An open mid-2000s magazine on a coffee table under a lamp, its print only grey lines, a "
          f"tape recorder beside it. {NO}", "img_magazine", "zoom_in")]),
    ("That should have ended it. Instead, somebody gave his quote a new ending: but there is something in the woods.",
     ["C04"],
     [dict(card("rows", "THE QUOTE", rows=[["WHAT HE SAID", "There is no Bigfoot, just like in real life."],
                                          ["ADDED LATER", "...but there is something in the woods."]]),
           bg_of="img_magazine", look="san_andreas")]),
    ("Kotaku looked into it in 2021. He never said that part. But it had already spread among the hunters as evidence.", ["C04"],
     [reuse("img_corkboard", "pan_left")]),
    ("Around 2010, the hunt filled YouTube: spooky TV theme music, green text on a black screen, and screenshots "
     "where the gameplay should be.", ["C05"],
     [ill("Retro, eerie, non-graphic. A dark room where an old monitor glows with a grainy night-vision style forest, green "
          f"light spilling over a webcam and cheap headset. {NO}", "img_myth_video", "zoom_in")]),
    ("Some of the strangeness was real, though. Cars rolled through the forest with nobody inside. Small planes fell out of "
     "the sky.", ["C06"],
     [ill(f"Eerie, non-graphic. {WOODS}; a battered empty old car rolls down a steep forest slope with its headlights on, "
          f"nobody in it. {NO}", "img_ghost_car", "pan_left"),
      ill("Tense, non-graphic. A small propeller plane flying far too low over pine trees in hazy golden light, seen from "
          f"below. {NO}", "img_plane", "pan_right")]),
    ("In 2024, Obbe Vermeij, once technical director at Rockstar North, explained both. The cars had spawned on "
     "slopes too steep for their brakes. The planes did check for obstacles, but could miss thin things, like trees.", ["C06"],
     [dict(card("rows", "EXPLAINED IN 2024", rows=[["GHOST CARS", "spawned on steep slopes"],
                                                 ["FALLING PLANES", "checks missed thin objects"]]),
           bg_of="img_ghost_car", look="san_andreas")]),
    ("And people who searched the game's files found no Bigfoot model, and no texture. The only thing in those woods was the "
     "people looking.", ["C07", "C08"],
     [reuse("img_clearing", "zoom_in"),
      ill(f"Atmospheric, non-graphic. {WOODS}; dozens of distant flashlight beams cross between the trees, pointing in every "
          f"direction, no figures visible. {NO}", "img_beams", "zoom_out")], {"pause_after": 0.5}),
]))

C.append(("ch03", "The Rat in the Tunnels", "GTA IV: a real secret nobody doubted, and a fake one nobody dropped.", 160, [
    ("GTA IV arrived in April 2008, with a secret you really could find. Inside its Statue of Happiness was a giant beating "
     "heart, held in place by chains.", ["C10"],
     [CARD, ill("Surreal, non-graphic, stylised. Inside a hollow green copper tower, a large glowing red heart-shaped lantern "
                f"hangs from heavy chains between iron beams. {NO}", "img_heart", "zoom_in")]),
    ("A door there carried a helpful sign. No hidden content this way.", ["C11"],
     [ill("Deadpan, non-graphic. A plain grey metal service door on a stone monument in the rain, two small blank brass plaques "
          f"on it, a sliver of red light under the door. {NO}", "img_door", "zoom_in")]),
    ("Video of it was online by April 30th. But the hunters wanted something stranger.", ["C10"],
     [reuse("img_heart", "zoom_out")]),
    ("Within weeks, forum threads were describing the Ratman: half man, half rat, living in the subway.", ["C12"],
     [ill("Ominous, non-graphic. A grimy, dim city subway tunnel with flickering lamps, a long hunched shadow with rat-like ears "
          f"stretched along the tiled wall, its owner out of view. {NO}", "img_ratman", "zoom_in")]),
    ("The evidence? Orange puddles near the tracks, and squeaks in the dark.", ["C12"],
     [ill("Grimy, non-graphic. Close view of rusty orange puddles between subway rails, ripples spreading, a lone bulb "
          f"reflected. {NO}", "img_puddles", "pan_right")]),
    ("Nobody has ever found a Ratman model, or a script for one, in the game's files.", ["C13"],
     [reuse("img_ratman", "zoom_out")]),
    ("Then, in 2025, a YouTuber called Gator Keys tracked down a faint laugh in the sewers of GTA V. GamesRadar reads it as a nod "
     "to the Ratman. The audio file's own name suggests something plainer: hobo laugh.", ["C14"],
     [ill("Creepy, non-graphic. A round brick sewer tunnel under a modern city, one shaft of daylight, sound-like ripples on "
          f"dark water, emptiness beyond. {NO}", "img_sewer", "zoom_in"),
      dict(card("rows", "THE LAUGH", rows=[["WHERE", "the sewers of GTA V"], ["FILE NAME", "hobo laugh"],
                                           ["THE READING", "a nod to the Ratman"]]), bg_of="img_sewer", look="liberty_city")],
     {"pause_after": 0.5}),
]))

C.append(("ch04", "Rockstar Plays Along", "Undead Nightmare (2010) and GTA V's The Last One (2013).", 150, [
    ("By then, Rockstar had started answering back. In 2010, Red Dead Redemption's Undead Nightmare let players hunt "
     "Sasquatch for real.", ["C20"],
     [CARD, ill("Moody, non-graphic. An old-west pine forest under a sickly green moon, a wooden hunting cabin with a lantern, "
                f"huge footprints in the mud. {NO}", "img_west_forest", "zoom_in")]),
    ("An old frontiersman swears they ate a little girl. So you track them down. They run. They don't fight back.", ["C20"],
     [ill("Sad, non-graphic. Large shaggy ape-like silhouettes fleeing away through misty pines at dawn, seen from behind at a "
          "distance. No people, no text.", "img_fleeing", "pan_left")]),
    ("The last one is sitting under a tree, in mourning. Its kind, it tells you, only ever ate berries and mushrooms.",
     ["C21"],
     [ill("Melancholy, gentle, non-graphic. A large shaggy ape-like creature sitting hunched with its back to us under a "
          "lone giant tree, scattered berries and mushrooms beside it, soft dawn light. No people, no text.",
          "img_mourning", "zoom_in")]),
    ("Suddenly, you were the monster in the story.", [],
     [reuse("img_west_forest", "zoom_out")]),
    ("GTA V followed in 2013, and hid its answer behind one hundred percent completion. A hunter sends Franklin after a "
     "Sasquatch in the hills.", ["C22"],
     [ill("Adventurous, non-graphic. A rocky river canyon in golden California light, a hunting rifle leaning on a boulder, a "
          f"tuft of brown fur caught on a branch. {NO}", "img_canyon", "pan_right")]),
    ("Franklin catches it, pulls off the head, and finds a man in a costume.", ["C22"],
     [ill("Comic, non-graphic. An empty shaggy brown ape costume lying on canyon rocks, its hollow mask head set beside it, "
          f"zip visible. {NO}", "img_costume", "zoom_in")]),
    ("A hoax, in a series famous for one. It looked like the punchline. It wasn't.", [],
     [reuse("img_costume", "zoom_to:0.6,0.5,0.45")], {"pause_after": 0.5}),
]))

C.append(("ch05", "The Golden Plants", "2015-2016: the hidden, playable Bigfoot and the beast hunt.", 165, [
    ("In September 2015, players noticed an odd new achievement in GTA V. You unlocked all animals for use in Director Mode. Or "
     "did you?", ["C23"],
     [CARD, ill("Curious, non-graphic. A dark living room, a television glowing with a small unreadable pop-up badge shaped like "
                f"a paw print, a controller on the carpet. {NO}", "img_achievement", "zoom_in")]),
    ("One Reddit user dug leftover coordinates out of the game's files, and at the end of them found a golden peyote plant. "
     "Eat it, and you turned into Bigfoot.", ["C23"],
     [ill("Magical, non-graphic. A small round glowing golden cactus growing alone on a foggy forest floor at dawn, light "
          f"catching the mist. {NO}", "img_cactus", "zoom_in"),
      ill("Wonder, non-graphic. First-person view of two huge shaggy ape-like hands held up against a foggy sunrise over a "
          "pine valley. No text, no logos.", "img_hands", "zoom_out")]),
    ("There were seven. They only grew in fog or snow, in the early morning, each on its own day of the week.", ["C24"],
     [dict(card("rows", "THE SEVEN PLANTS", rows=[["WEATHER", "fog or snow"], ["TIME", "early morning"],
                                                ["DAY", "a different one for each"]]), bg_of="img_cactus", look="hd_universe")]),
    ("Solve all of that, and it became a different hunt. You, as Bigfoot, roar into the trees. Something roars back. You "
     "follow.", ["C25"],
     [ill("Tense, non-graphic. A foggy moonlit pine forest seen from a ridge, birds scattering from one distant patch of trees "
          f"as if from a loud sound. {NO}", "img_roar", "zoom_in")]),
    ("It was June 2016 before a player named Louis LeBlond made the first kill. He said more than thirty people had worked on "
     "it. The prey was a werewolf-like beast, a tribute, he said, to the film Teen Wolf.", ["C25"],
     [ill("Dramatic, non-graphic. A wolf-like shadow with a long coat of hair cast on a rock wall by a full moon, the creature "
          "itself out of frame. No people, no text.", "img_beast", "zoom_in"),
      ill("Triumphant, non-graphic. A desk covered in scribbled maps, weather symbols and a seven-day calendar with every day "
          f"ticked, morning sun coming in. {NO}", "img_solved_desk", "pan_right")]),
    ("Ten years after Donovan said there was no Bigfoot, players could be him.", ["C03", "C23"],
     [reuse("img_hands", "zoom_in")], {"pause_after": 0.5}),
]))

C.append(("ch06", "The Mural on the Mountain", "Mount Chiliad, 2013-2025.", 205, [
    ("GTA V's biggest hunt started with a picture. In the cable car station on top of Mount Chiliad, there's a mural of the "
     "mountain itself.", ["C30"],
     [CARD, ill("Mysterious, non-graphic. A weathered wooden cable car station on a mountain summit at blue hour, its door open, "
                f"one lamp lit inside. {NO}", "img_station", "zoom_in")]),
    ("Below it are three symbols: a UFO, a cracked egg, and a man with a jetpack.", ["C30"],
     [ill("Cryptic, non-graphic. Three original faded red cave-painting style symbols on a wooden wall: a simple flying disc, a "
          "cracked egg, a stick figure with flames under a backpack. No letters, no logos.", "img_symbols", "pan_right")]),
    ("Within about a week of the game's launch, there was a forum on Reddit devoted to solving it.", ["C31"],
     [ill("Obsessive, non-graphic. A wall of pinned mountain maps, contour lines and tunnels drawn in red marker, a laptop "
          f"glowing in the dark. {NO}", "img_theory_wall", "zoom_out")]),
    ("The UFOs turned out to be real. Finish the game completely, stand on the summit at three in the morning, in a storm, and "
     "one hangs overhead.", ["C32"],
     [ill("Awe, non-graphic. A huge glowing disc-shaped craft hovering in storm clouds above a mountain lookout deck at "
          f"night, lightning behind it. {NO}", "img_ufo", "zoom_in")]),
    ("But nobody could find the jetpack. By early 2016, PC Gamer found the mood turning sour. We've made absolutely no progress, "
     "one member wrote, since the fourth UFO was discovered.", ["C33"],
     [reuse("img_theory_wall", "zoom_to:0.4,0.5,0.45"), reuse("img_symbols", "zoom_to:0.8,0.5,0.45")]),
    ("Then, in December 2017, GTA Online opened the mountain. The Doomsday Heist put a hidden missile base inside it, and "
     "added a working jetpack.", ["C34"],
     [ill("Epic, non-graphic. A vast concrete missile silo hidden inside a hollow mountain, catwalks, warning lights, a huge "
          f"rocket in shadow. {NO}", "img_silo", "pan_left"),
      ill("Exciting, non-graphic. An original bulky metal jetpack on a stand in a concrete hangar, orange work lights, steam. "
          f"{NO}", "img_jetpack", "zoom_in")]),
    ("So was that the answer? In 2025, Gator Keys argued for something simpler. The mural just points you to the UFOs. The "
     "reports behind this video cite no confirmation from Rockstar.", ["C35"],
     [dict(card("timeline", "THE CHILIAD HUNT", reveal=True, cues=["answer", "2025", "Rockstar"]), id="v_chiliad",
           events=[{"year": 2013, "label": "THE MURAL", "sub": "GTA V", "look": "hd_universe"},
                   {"year": 2017, "label": "THE JETPACK", "sub": "GTA Online", "look": "hd_universe"},
                   {"year": 2025, "label": "A SOLUTION?", "sub": "unconfirmed", "look": "neutral"}],
           bg_of="img_station", look="hd_universe")]),
    ("A former Rockstar Leeds programmer, Ben Hinchliffe, has said some Easter eggs went in just to mess with people.", ["C36"],
     [reuse("img_station", "zoom_out")], {"pause_after": 0.5}),
]))

C.append(("ch07", "The Gliding Man", "GTA VI side secrets: the Skunk Ape quest and the unsolved logbooks.", 225, [
    ("Which brings us to GTA VI. This time, the cryptid is there on purpose: the Skunk Ape, Florida's own swamp Bigfoot. A man "
     "named Kirk puts up fliers, and sends you into the swamp to find its effigies.", ["C40"],
     [CARD, ill("Humid, eerie, non-graphic. A cypress swamp at sunset with hanging moss, a crude figure of twigs and reeds tied to "
                f"a trunk, still green water. {NO}", "img_swamp", "zoom_in"),
      ill("Quirky, non-graphic. A sun-bleached wooden noticeboard by a swamp road with a blank paper flier showing only a rough "
          f"sketch of a shaggy shape. {NO}", "img_flier", "zoom_out")]),
    ("Rob Nelson, of Rockstar North, told Kotaku why they do it. We love it, he said. You never know whether it's real "
     "paranormal stuff, or it's phony paranormal stuff.", ["C41"],
     [reuse("img_swamp", "pan_left")]),
    ("The one players can't crack is up in Mount Kalaga National Park. There are four fire lookout towers. One of them has "
     "burned.", ["C43"],
     [ill("Desolate, non-graphic. The charred skeleton of a wooden fire lookout tower on a forest ridge, thin smoke, grey "
          f"morning sky. {NO}", "img_burned", "zoom_in"),
      reuse("img_tower", "pan_right")]),
    ("In the others are logbooks. They start with routine notes about the weather. Then strange lights. Then sketches of a "
     "figure, and a question: who is the Gliding Man?", ["C44"],
     [ill("Unsettling, non-graphic. An open notebook on a lookout tower desk by lantern light, its writing only illegible "
          f"scribble, a rough charcoal sketch of a tall thin shape with very long outstretched arms. {NO}", "img_logbook",
          "zoom_in"),
      ill("Unsettling, non-graphic. View from a dark lookout cabin window over a moonlit forest, a faint tall shape with long "
          f"arms drifting just above the treetops, almost lost in mist. {NO}", "img_glider", "zoom_in")]),
    ("On June 16th, the entries end: smoke, a fire, and an order to evacuate. The log never says who gave it.", ["C45"],
     [reuse("img_burned", "zoom_to:0.5,0.35,0.45")]),
    ("One fan theory ties him to the game's UFO, because static on the burned tower's radio is said to match a car from the alien "
     "quest. It's only a theory.", ["C46"],
     [ill("Eerie, non-graphic. A scorched two-way radio on a blackened windowsill with one small light still glowing, forest "
          f"beyond. {NO}", "img_radio", "zoom_in")]),
    ("As of mid-December 2026, it's still listed as unsolved. Players have found his drawings. No one has shown "
     "the man himself.", ["C47", "C44"],
     [dict(card("rows", "THE GLIDING MAN", rows=[["FOUND", "logbooks and sketches"], ["NOT FOUND", "the Gliding Man"],
                                                ["STATUS", "unsolved, 15 December 2026"]]), bg_of="img_glider",
           look="hd_universe")], {"pause_after": 0.6}),
]))

C.append(("ch08", "Still Looking", "Conclusion and the comment question.", 100, [
    ("In 2004 there was nothing in the woods, so players put something there. The makers denied it. Then they joked about it. "
     "Then they built it in.", ["C08", "C50"],
     [CARD, dict(card("worlds", "THE SAME HUNT", reveal=True, cues=["denied", "joked", "built"]),
                 panels=[{"title": "DENIED", "sub": "2005", "image": "img_woods", "look": "san_andreas"},
                         {"title": "JOKED", "sub": "2013", "image": "img_costume", "look": "hd_universe"},
                         {"title": "BUILT IN", "sub": "2015-2026", "image": "img_swamp", "look": "hd_universe",
                          "focus": True}])]),
    ("Nelson says he hopes GTA VI will have things for people to be finding for a long time to come.", ["C42"],
     [reuse("img_tower", "zoom_out")]),
    ("Maybe the Gliding Man is one of them, and someone will catch him next week. Or maybe he's only a drawing, and the "
     "hunt is the point.", ["C47"],
     [reuse("img_glider", "zoom_out")]),
    ("So which GTA myth did you fall for? Tell me in the comments.", [],
     [reuse("img_beams", "zoom_in")], {"pause_after": 3.0}),
]))

SPEECH_WPS = 167 / 60
MAX_HOLD = 7.5
REFRAMES = ["zoom_to:0.3,0.4,0.5", "pan_left", "zoom_to:0.7,0.55,0.5", "zoom_out", "zoom_to:0.5,0.3,0.45", "pan_right"]


def engagement_pass(chs):
    """Same free pass as episodes 1-3: a long line gets a second, reframed shot of its own image (never a paid image)."""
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
    dos = {"topic": "The hunt for GTA's Bigfoot: player-made myths, 2004-2026", "scope": prod["scope"],
           "research_status": f"Research pass by Claude (agent) on {TODAY} from WebFetch page summaries and search results in "
                              "that session. Nothing checked in-game or by a human.",
           "thesis": prod["thesis"], "sources": SOURCES, "claims": CLAIMS,
           "open_questions": [
               "C43-C47 (Gliding Man): recent press and fan guides; the mystery may be solved after recording. The narration "
               "dates its status to mid-December 2026; pin a comment if it is solved.",
               "C05, C11, C14, C21, C31, C33, C36, C42 and C46 each rest on one outlet or source family; narrated as reported."]}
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
