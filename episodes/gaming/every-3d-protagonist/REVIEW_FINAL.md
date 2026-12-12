# Episode 2: REVIEW_FINAL ("Every 3D-Era GTA Protagonist: How They Rose & What Happened After")

> **Superseded wording:** the owner approved the script on 2026-12-01 after a final polish. The approved narration is in [SCRIPT_DRAFT.md](SCRIPT_DRAFT.md); the script quoted below is the earlier revision.

Response to the editorial review of 2026-12-01. **Nothing paid, nothing published, nothing merged.**

**Production readiness:** the script, sources and dry run are ready. Three owner decisions remain open (see the end of
this document): approving the script, merging the production button, and choosing a footage and thumbnail-art source.

## 1. Summary of changes

| Review item | Done |
|---|---|
| Fort Staunton | Added to Toni's chapter. On Donald Love's orders, Toni drives a van of 8-Ball's explosives into old subway tunnels and the district comes down. Then the tie to GTA III: three years later, Fort Staunton is a fenced-off construction site held through a Cartel front company (Panlantic). |
| Varied chapter openings | **Tommy** opens on Sonny's "twenty-four carat gold". **Toni** opens cold on "his own mother puts a hit on him". **Mike** opens on Vinnie's car exploding. **Claude** opens on "his girlfriend shoots him". Vic and CJ keep their openings (setting, phone call). The case file now comes after each hook rather than in a fixed slot. |
| Toni reframed | Closing chapter: all six are betrayed by someone close, *including* Toni, whose mother puts a hit on him. "What sets Toni apart is loyalty. Whatever happens, he never turns on the Leones." The BETRAYED BY board now has six rows. |
| Connections and case files | Kept: Vic dies in Tommy's opening scene; CJ and Claude race over Catalina; Toni gives Claude work; 8-Ball's arrest links Advance to GTA III; Donald Love takes notes in 1986 and uses the same trick in 2001. All six case files and outcome stamps are kept. |
| Accuracy fixes found while checking | **Torini:** he is killed when Toni shoots down his escape helicopter (mission script), not simply "at the lighthouse". **Maria's fate:** the 2026 statement by GTA III's former technical director is added and labelled as one developer's view; Rockstar's official answer is still "some think he did, and some think he didn't". |
| Runtime | 1,853 words, about 12.5 minutes at 0.9, measured at episode 1's 167 wpm speaking pace. No filler. |
| Budget | Unchanged: $10 episode cap, $8 per run, narration 0.9, fail-closed checks, ledgers and caches. |

## 2. Gameplay footage: what is done, and the decision needed

**Done (automated):**
- The script has **9 footage slots** at the moments footage helps most:
  - GTA III: Claude's betrayal, the bridge, the dam;
  - Liberty City Stories: the Fort Staunton tunnels, and GTA III's construction site;
  - Fort Baxter, Diaz's mansion, Grove Street, and the fire-truck finale.
- `draft/register_footage.py SLOT FILE --start --end --source --permission --license-ref --attribution` cuts a clip to
  at most **6 seconds** (so there are no long cutscenes) and records it in `assets/provenance.json`, along with:
  - its source, timestamps, rights status, license link and attribution.
- The builder uses every registered clip and drops empty slots, so the AI illustration beside each slot carries the
  shot until footage exists. With all slots filled, footage leads each of those moments and illustrations become
  supplemental.
- The pipeline's existing checks already block publishing a clip whose rights are unverified.
- No pipeline code changed.

**Not done, deliberately: automatically downloading footage, trailers or artwork.**
- Project rule: footage is never downloaded, and the owner supplies it with its rights recorded.
- Rockstar's posted policy allows occasional non-commercial fan use; monetized use is outside its stated scope.
- Pulling trailers or playthroughs off YouTube also breaks YouTube's terms.

**Ways to get footage without a recurring chore:**
- **One-time licence (recommended):** a single written licence from a no-commentary playthrough channel for its 3D-era
  footage. The licensor shares a folder once, and Claude registers clips per episode from there. This is the only
  route that is both automated and clean for monetization.
- **Owner capture:** the Definitive Edition trilogy covers GTA III, Vice City and San Andreas, but not Liberty City
  Stories, Vice City Stories or Advance. Every episode would need new capture.
- **Official Rockstar trailers under Rockstar's policy:** possible for a non-monetized video. Risky once the channel
  is monetized.

## 3. Thumbnail concepts

There are three concepts, each with six character slots:
1. **WHAT HAPPENED TO THEM?** Six portraits in a row under the question. The hook is curiosity.
2. **EVERY GTA PROTAGONIST**, with a "3D ERA · 1984-2001" tag. Big text on the left, a 3x2 grid on the right.
   *Note:* the words alone over-promise, since the GTA IV and GTA V protagonists are not in it. The tag fixes
   that.
3. **SIX LIVES. ONE WORLD.** Six full-height strips with one band of text across them.

**How the art gets in:**
- Recognizable characters need **official Rockstar artwork**. I can't draw a Rockstar character, and the project
  rule bars it too.
- The compositor (`draft/thumbnails.py`) drops in PNG cut-outs registered as `thumb_<name>` with their source and
  rights. Empty slots show labelled placeholders (mockups attached).
- The rights question is the same as for footage. The licence route covers it if the licence includes artwork or
  screenshots.
- **Mobile readability:** each headline is 74-92 px on a 1280x720 frame, two to three words per line, with a heavy
  outline.

## 4. Fact-check results

**Evidence tiers for the 81 claims the script uses:**
- **6 matched to a mission transcript or script**, which quotes game dialogue:
  - Big Smoke's last words;
  - Torini's helicopter;
  - Vinnie's "death";
  - "this is business";
  - Sonny's lines about Tommy's fifteen years in prison;
  - the "twenty-four carat gold" line.
- **5 more checked against transcripts this round:**
  - C10: CJ, Claude and Catalina ("Farewell, My Love...");
  - C26: the dam and the gunshot ("The Exchange");
  - C20 and C21: Vinnie, and 8-Ball's arrest ("Freedom Flies");
  - C16: Torini.
- **32 backed by a wiki plus press or an encyclopedia.**
- **33 backed by wikis only.** The three main wikis (gta.wiki, Grand Theft Wiki, Fandom) are separate communities but
  often share wording. Treat these as one family, not independent proof. They are mostly mission-level detail
  carried over from episode 1.
- **7 real-world facts:** Rockstar's statements, release facts and the developer interview.
- **3 interpretations, labelled as such in the narration:**
  - every protagonist is betrayed by someone close;
  - Toni is the exception in loyalty;
  - Love re-uses Avery's playbook.

**Rockstar's 2011 Q&A:**
- The original page is "Grand Theft Auto III: Your Questions Answered – Part One", Rockstar Newswire, Dec 15, 2011,
  at https://www.rockstargames.com/newswire/article/19861/
- It could not be opened from Claude's workspace (blocked).
- Its wording is matched in independent reproductions: a GTAForums post the same day, iGrandTheftAuto, and PowerUp
  Gaming. **One-click owner check: open that link.**

**Unresolved: flagged in the script, never stated as fact:**
- Whether Claude shot Maria. Rockstar is ambiguous; the 2026 developer statement is one person's view and has a
  single press source (PowerUp Gaming).
- What became of Claude, Tommy, CJ, Toni and Mike after their games.
- How Vic got back into the drug trade between 1984 and 1986.
- **How 8-Ball's hands were hurt. The sources disagree:**
  - Rockstar's 2001 promotional newspaper says a policeman poured hot fat on them during his arrest;
  - wiki accounts of Advance describe burns in a Cartel ambush.

  The script states only that he was injured, arrested, and bandaged in GTA III.

**Not verified against actual gameplay:** nobody here has the games. The strongest remaining check is watching the
flagged cutscenes in a published playthrough (viewing only).

## 5. Shot breakdown and cost

- **137 shots:** 38 illustrations, 31 text cards (case files, boards, quote and outcome stamps), 8 chapter cards and 60
  reframes, plus 9 footage slots, filled only when licensed footage exists.
- **No shot runs over 7.5 seconds.**
- **Estimate: $5.26.**
  - 40 images: $2.23.
  - Narration, 10,130 characters at 0.9: $3.03.
  - It fits the $10 cap.
  - Footage, if licensed, adds no API cost. A licence's own fee would be separate and is the owner's decision.

## 6. Dry-run QC (offline, placeholder voice and images)

- **Result:** QC **passed**.
  - 1920x1080, H.264.
  - It decodes to the end, and its duration matches.
  - Loudness -14.0 LUFS, true peak -2.6 dBTP.
- **Length:** 13.9 minutes with the slower placeholder voice. Expected about 12.5 minutes with the real narration.
- **Description:** 4,609 characters, within YouTube's limit. It links to the full SOURCES.md.
- **Storyboard check:** passed, with 0 errors and 0 warnings.

## 7. Production readiness

| | Status |
|---|---|
| Script, research, visuals plan | Ready for approval |
| Spending safeguards | Ready ($10 / $8, fail-closed, ledgers and caches) |
| Production button | PR #26, **waiting for the owner's OK to merge** |
| Gameplay footage | Slots ready; **needs the owner's choice of source** (licence recommended) |
| Thumbnail character art | Compositor ready; **needs official art with rights** (same decision) |

**Can produce now?** Yes, as an illustration-led episode. The owner approves the script, merges #26 and presses RUN.

**For the gameplay-driven test this review asks for:** licensed footage first. Then re-run the builder ($0) and
produce. The paid cost is the same.

## Revised script

**Six Lives, One World**

Six criminals. One shared world. Seventeen years of story, from 1984 to 2001.  
One of them dies in another's opening scene.  
One wins another's garage in a street race, and loses his girlfriend to him.  
And one gives jobs to a silent newcomer who will end up killing his boss.  
These are the protagonists of Grand Theft Auto's 3D era: how each of them rose, how each story ended, and what we know about what happened after.  
Full spoilers ahead for all six games. Nothing here spoils GTA VI.  

**One Universe**

Rockstar calls this world the 3D Universe. It began with Grand Theft Auto III and ended with Vice City Stories.  
It is its own continuity. The top-down games before it and the HD games after it, GTA VI included, are separate worlds that reuse the same city names.  
So we'll go in story order, not release order: 1984 and 1986 in Vice City, 1992 in San Andreas, then 1998, 2000 and 2001 in Liberty City.  

**Victor Vance: The Soldier**

Victor Vance is a corporal in the U.S. Army, stationed at Fort Baxter outside Vice City.  
He's there for family. His brother Pete needs asthma medication, and Vic needs the money.  
His sergeant, Jerry Martinez, uses that. He makes Vic the middleman in a drug business on the base, then frames him, and Vic is dishonorably discharged.  
With nowhere else to go, Vic goes to work for a trailer-park gang boss. When that boss is killed, Vic takes over his businesses, and with his brother Lance the gang becomes the Vance Crime Family.  
Vic keeps saying he wants out of the drug game. Every job pulls him deeper in.  
Then Vic and Lance steal a load of cocaine from Martinez. It turns out to belong to the Mendez brothers, the most powerful drug kingpins in the city.  
To turn the brothers against Martinez, Lance pastes the sergeant's photo onto a government ID and passes him off as a federal drug agent.  
The brothers turn on the Vances, and the war that follows costs Vic dearly: Louise, the woman he loves, dies after the Mendez brothers kidnap her.  
In the final mission, Vic attacks the Mendez Building and kills Diego Mendez and Jerry Martinez on the roof.  
Afterward, Lance suggests hiding the leftover cocaine to sell later. Vic's answer: I am not interested.  
Vic and Lance agree to leave town and lay low.  
What happened after? Two years later, Vic is the dealer at a drug deal in Vice City, and he's killed in the ambush that opens the next game. The games never show how he got back in.  

**Tommy Vercetti: The Inheritor**

Vice City is twenty-four carat gold these days. That's how Sonny Forelli sends Tommy Vercetti south in 1986.  
Tommy has just served fifteen years in prison. His job is to oversee a drug deal and expand the family's business.  
That's the deal where Vic Vance dies. It's ambushed, and the money and the cocaine are gone.  
Working with Lance Vance, Vic's brother, Tommy learns that Ricardo Diaz's gang carried out the ambush.  
Tommy and Lance storm Diaz's mansion and kill him, and Tommy takes the mansion and Diaz's empire.  
Along the way, a real-estate developer named Avery Carrington has him start a gang war at a funeral, just to drive property prices down. Avery's young protégé, Donald Love, takes notes.  
His crew robs a bank called El Banco Corrupto Grande, which means the big corrupt bank.  
From there he builds an empire of his own, from a film studio to a print works turning out fake money.  
When Sonny comes to collect, Lance betrays Tommy. Tommy kills them both and ends 1986 as the most powerful man in Vice City.  
What happened after? Very little is shown. By 1992 he has sent his lawyer, Ken Rosenberg, to rehab in San Andreas, and he won't take Ken's calls.  
The games never return to him. As far as anyone knows, he's still out there.  

**Carl Johnson: The One Who Came Home**

In 1992, Carl Johnson gets a call from his brother Sweet: their mother has been killed in a drive-by.  
CJ has spent five years in Liberty City. He comes home to Los Santos for the funeral.  
Before he reaches home, corrupt officers from the C.R.A.S.H. unit, led by Frank Tenpenny, pick him up, take his money and make it clear they're watching him.  
He finds friends dead and rival gangs running the neighborhood.  
The drive-by that killed his mother was meant for Sweet. The getaway car was a green Sabre.  
When CJ finally finds that car, Big Smoke and Ryder, two of his oldest friends, are standing beside Tenpenny. Sweet is ambushed and arrested.  
CJ is forced out of Los Santos, and his rise happens across the rest of San Andreas.  
A government agent named Mike Toreno promises to get Sweet out of prison, if CJ works for him.  
In San Fierro, CJ corners Ryder at Pier 69 and kills him.  
He also wins a garage in a street race. Its owner is a silent racer named Claude, nine years before GTA III, and Claude's new girlfriend Catalina leaves CJ to go east with him.  
In Las Venturas, he pulls off a casino heist with the Triads.  
Toreno keeps his word. Sweet is released, and the brothers take Grove Street's territory back.  
When Tenpenny is acquitted in court, the city erupts in riots.  
In the final mission, CJ kills Big Smoke, who dies insisting that everyone will remember his name.  
Tenpenny flees in a fire truck, crashes off a bridge over Grove Street, and dies there. The riots end.  
After the credits, CJ is back on Grove Street. Rockstar has never shown him again.  

**Toni Cipriani: The Loyal Soldier**

Toni Cipriani's own mother puts a hit on him.  
She's unimpressed with her son, and she only calls it off once he's made.  
It's 1998, six years after San Andreas. Toni has just come home to Liberty City after four years laying low abroad, for killing a made man for the Leone family.  
He returns to a three-way war between the Leones and two rival families, the Sindaccos and the Forellis.  
On Salvatore's orders he kills the mayor, who is in the Forellis' pocket, and campaigns for the Leones' candidate, Donald Love.  
Love loses, and the new mayor has Salvatore arrested. Toni keeps taking orders anyway, visiting him in prison posing as his lawyer.  
Love also has a job of his own for Toni: a van full of 8-Ball's explosives, driven into old subway tunnels under Fort Staunton, a whole neighborhood on Staunton Island. The district comes down.  
If you played GTA III first, you've already seen what's left. Three years later, Fort Staunton is a fenced-off construction site, held through a front company for the Colombian Cartel.  
He also kills Paulie Sindacco, the head of a rival family.  
Behind the whole war is the Sicilian Mafia. Its underboss, Massimo Torini, has been setting the families against each other.  
When Torini kidnaps the new mayor, Toni and Salvatore chase him out to the lighthouse on Portland Rock, and Toni shoots down his escape helicopter.  
The rescued mayor has to grant the Leones protection.  
The Leones come out as the city's dominant Mafia family, and Toni is made a capo.  
What happened after? Three years later, in GTA III, Toni is still a Leone capo, older and heavier, and he's giving jobs to a newcomer named Claude.  
That's the last we see of him. By the end of GTA III, the Leone family's fate is unknown.  

**Mike: The Forgotten One**

Mike arrives to meet his partner Vinnie, and watches Vinnie's car explode.  
They were supposed to leave Liberty City that day. They had saved enough money to quit crime for good.  
His game, Grand Theft Auto Advance, was a top-down game for the Game Boy Advance, but it belongs to the 3D Universe: Liberty City, 2000, a year before GTA III.  
Mike goes to work for the city's criminals, hunting whoever killed his friend.  
Familiar faces show up along the way, including the bomb maker 8-Ball and Asuka Kasen of the Yakuza.  
The truth is worse. Vinnie faked his death to run off with all their money, and killed people to keep Mike from finding out.  
Mike kills Vinnie and escapes Liberty City on a cartel boss's private jet.  
One loose thread: Mike's ally 8-Ball ends the game injured and arrested. A year later, GTA III opens with 8-Ball in a prison van, both hands bandaged, sitting next to Claude.  
Mike himself is never mentioned again.  

**Claude: The Silent One**

The first thing that happens to Claude in GTA III: his girlfriend shoots him.  
He and Catalina have just robbed a bank in Liberty City. On the way out, she shoots him and leaves him for the police.  
Claude never says a word, so his past comes from other people. In San Andreas, in 1992, he and Catalina leave together, and they spend years robbing banks across the country.  
On the way to prison, his convoy is ambushed on the Callahan Bridge. A bomb wrecks the bridge, and Claude escapes with a fellow prisoner, 8-Ball.  
8-Ball gets him work with the Leone family, and he rises fast.  
Then Don Salvatore Leone turns on him, and Salvatore's wife Maria saves his life.  
Claude goes to work for the Yakuza. His first job for them is killing Salvatore.  
Then Donald Love hires him to kill Asuka's brother Kenji while posing as the Cartel, so the two gangs go to war and property prices fall.  
It's the trick Love watched Avery Carrington use in Vice City fifteen years earlier. The apprentice learned his lesson.  
And the trail leads back to Catalina, who is now running the Colombian Cartel.  
In the final mission, she holds Maria and demands half a million dollars.  
Claude brings down her helicopter, killing her, and rescues Maria.  
As they walk away, Maria starts complaining. A gunshot. Black screen.  
Asked in 2011 whether Claude shot her, Rockstar said: some think he did, and some think he didn't.  
In 2026, the game's former technical director, Obbe Vermeij, was blunter in an interview: he kills her, obviously. Rockstar itself has never confirmed it.  
Asked whether Claude survived, Rockstar was clearer: he certainly isn't dead. What else became of him, they don't know.  

**What They Share**

Every one of these six is betrayed by someone close.  
A sergeant framed Vic. Lance turned on Tommy. Big Smoke and Ryder turned on CJ. Toni's own mother put a hit on him. Vinnie faked his death on Mike. Catalina shot Claude.  
What sets Toni apart is loyalty. Whatever happens, he never turns on the Leones.  
And only one of them is shown dying: Vic, in the first minutes of Vice City.  
The rest simply walk out of their stories. Tommy stops answering calls, CJ stays on Grove Street, Toni fades from view, Mike flies away, and Claude walks off after a gunshot.  
After 2001, the 3D Universe ended there. Rockstar's next games started a new world from scratch.  
Which of the six got the best ending? Tell us in the comments.  