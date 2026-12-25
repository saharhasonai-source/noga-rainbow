# ארייה והקשת האבודה

A Hebrew reading and writing game with nikud for a 5-year-old, with a unicorn. The owner writes in Hebrew: answer in Hebrew.
The game is one page, `index.html`: no build step, no framework, voice clips and font embedded as base64. It also runs alone, without the files beside it.
Beside it, only for installing and offline play: `sw.js`, `manifest.webmanifest`, `icons/` (drawn by `tools/icons.py`). After any change to the page, run `python3 tools/release.py`, or installed copies will not get it; `tests/pwa.py` fails if you forget.

The button הורדה on the home screen (`#get`, asked by the owner) opens the steps for iPhone and Android, and on a computer a QR code of the live address. It hides inside the installed app. On iPhone the installed copy has its own storage, so the sheet offers to copy the progress.

## Plan
`PLAN.md` (Hebrew) is the development plan: 8 stages in order, each with goal, tasks, exit criterion and risks. Read the current stage before working, do not start a stage before the previous one meets its criterion, and tick tasks and update the status table as you go. Items marked **החלטה** need the owner's answer.

## What the owner asked for
- Teaches reading and writing, very appealing to small children, unicorns.
- In "שומעים", a wrong cookie says only its own sound, never the target again. A separate button, "לשמוע שוב", repeats the target.
- The unicorn is called ארייה (`אַרְיָה`, said "arya"), changed from נוגה on 2026-12-25. The repository, the address and the storage names keep `noga`: progress depends on them.
- Every step forward gives something to put on the unicorn, so that children want to go on. She hatches from an egg and grows, with a progress bar. Growing is slow on purpose, and each time there is a new egg with a new animal (asked on 2026-12-25).
- She does not want to record voices herself.
- The voice must sound like real Hebrew. Two earlier voices were rejected or failed: the app's own TTS, and MBROLA hb2 (robotic). Do not go back to them.

## The game
Screens: אותיות (learn), שומעים (feed), קוראים (read), בונים (build), זיכרון (memo), כותבים (write), משפטים (sent, opens in world 2), צלילים (first), החדר (room), אלבום (album). Also the story (tale, after a world's letters are first met, and from the map) and the night screen (night).
Twelve worlds, one more every 3 stars; `S.base` shifts this for children who had finished the first six. Vowels by world: `VOW` (a 1, i 6, o 7, e 8, u 9). Hebrew only, no other languages.
A syllable key is letter + vowel, such as `דa`. The soft ב כ פ are letters of their own, `V` `X` `F`. Final letters are in `FIN`: a card (`ם-`) and strokes, no sound. `ID` gives the letter of a tile. In a word, a tile holds one consonant with its vowel, vav included: `שׁוֹ ר`.
Data in the script: LET (letters, strokes), FIN, W (words), SENT (sentences), EX and CARDS (letter cards), PIC (SVG pictures), WORLD, WEAR, ROOM, TALE.
Words use only letters and vowels their world has taught (`all.py` checks). `LIKE` lists pictures a child could confuse, such as גג and בית: they never share a question. Add to it when adding pictures.
Progress is in localStorage under `noga1`. Keep that key and its fields. A new field goes in `EMPTY` and in `clean`, which checks backups before they are restored.
Letters that sound alike never appear together in one question (`soft`: א ה ע, ט ת, כ ק, ח and soft כ, ו and soft ב). They share one clip (`SAME`), except ה.
Gifts: one for each star. `WEAR` is [key, name, place], `ART` the drawings, `CROP` the close-up of each place, `MGIFT` the manes. `offer` shows two and the child picks one; `S.own` holds what she has, `S.on` what she wears, one thing in each place. A gift not taken waits on the home screen (`owed`). Friends `f1` to `f12` come from the story and follow `S.tale`. Keep it free of chance, daily streaks and loss.
Growth: `KIND` is the family: 0 Arya, then dragon, kitten, bunny, fox, fawn, panda. One grows at a time by stars (`pts`, counted from `S.base`); `ages` and `next` hold the pace: Arya 2, 8, 18, 28, 38, then a new egg at 42, and one more every 22. `who` is the one growing, `ageOf(k)` its age, `S.pal` the one the child chose for the home screen, `dressed` somebody who can wear a gift. `S.grew` keeps the age Arya reached when growing was faster: nobody shrinks or goes back to the egg.
Drawing: `uni(on, viewBox, age, animal)` calls `egg`, `pony` (Arya) or `beast` (the others). All share one build, so clothes are drawn once, for the grown Arya, and shrink by `AGE`. A new animal is one entry in `KIND` plus a mark in `MARK` and two clips. `S.crack` counts right answers since the egg came. `meter` is the bar, `evolve` the change itself, `path` the family screen. Shared paints (`PAINT`) must stay outside the screens, or they fail when a screen is hidden.
Review: `S.box` holds [box 1 to 5, due day, tries] for each syllable and word, filled by `result`, read by `draw`. A box rises only when its day has come. `S.lv` is the level of each game: 2, 3 or 4 answers.
Play time: `S.days` (seconds by day), `S.limit`. With a limit set, the parents' panel asks a multiplication question (`gate`).

Screen height: iPhone Safari lays its address bar over the page and counts `vh` without it (the owner saw hidden letters on 2026-12-25). `fit` measures the free height and sets `--h` and `--vh`, and decides the height and orientation media queries itself. In CSS write `calc(var(--vh,1vh)*N)`, never plain `Nvh`.

## Voice
- BlueTTS 3.1.0, voice "maya", chosen by the owner in a blind test on 2026-12-25. Every clip is generated; keep the credit and the "computer-generated" line in the parents' panel.
- License: code MIT, audio decoder OpenRAIL-M (use restrictions, must disclose machine-generated audio), voice style from LibriTTS-R (CC BY 4.0, credit). Commercial use is allowed, unlike the old voice.
- `voice/blue/build.py` holds the phonemes of every clip and makes them: `make`, `pick`, `final`, then `voice/embed.py`. Its docstring says how to set it up and fix one clip. `picks.json` records the chosen take (seed) of each clip. The weights stay outside git.
- A new word needs a phoneme line there: stress mark before the vowel, `ʁ χ ʃ ɡ j ʔ`. Feed phonemes, never vocalized text: some versions strip nikud.
- `voice/blue/review.py` builds the page where the owner hears and marks every clip.
- `gen.py`, `asr.py`, `page.py`, `page.html` in the same folder made the blind test.
- Old voice, no longer in the game: `voice/build_voice.py`, `voice/words/`, `have.json` (Open Hebrew Bible Project, CC BY-NC 4.0). Running `build_voice.py` and then `embed.py` brings it back. `sent.json` is still the sentence list.
- Order of voices in `speak()`: family recording, own clips, the device's Hebrew voice, Claude's voice, a Latin hint for the adult.

## Open
- Stage 1: the owner approved card ל (לַיְלָה). Still open: trying the game on a real iPhone and Android.
- The owner approved the first 86 clips on 2026-12-25. Everything after them is not heard yet: 100 words, the syllables with o, e, u and the new letters, 24 sentences, the story.
- Stages 3 to 7 were built on 2026-12-25 at the owner's request, see `PLAN.md`. Left: her listening, a real phone, one or several child profiles, stage 8.
- Login for chosen people only: postponed by the owner. GitHub Pages cannot do it on a free account; Cloudflare with a private repo was suggested.
- Publishing: public repo `saharhasonai-source/noga-rainbow`, branch `main` (local branch `public`), chosen by the owner on 2026-12-25 (not Netlify, not Claude). GitHub Pages serves `main` from the root once the owner turns it on in Settings, Pages; the address is then https://saharhasonai-source.github.io/noga-rainbow/. Every push to `main` changes the live game, so run the tests first. Keep the address: progress is saved per address. Never push the older local branches, their commits carry the owner's name and email. Commit as Claude, not as the owner.
- `S.met`, `S.tale`: the last world whose letters were met and whose chapter was told.

## Tests
`pip install playwright`, Google Chrome installed, then `python3 tests/run.py` (about 2 minutes). It starts its own server on port 8123, runs everything at once and exits 1 on any failure. `SEED=7` changes the random draws; `run.py all cut` runs only those scripts.
`q.py` and `n.py` play every game (a part can run alone, for example `n.py sent`), `cap.py` measures real sound output, `cut.py` checks interrupted sounds, `b.py` checks small phones, `ios.py` checks that nothing hides under the address bar of iPhone Safari, `more.py` checks the first-sound game, the room, touch, play time and the report, `pwa.py` checks offline play, updates and backup, `all.py` checks the data: clips, timings, pictures, strokes, and that each card's word starts with the card's letter and sound.
To run one script by hand, start it from `tests/` with `python3 -m http.server 8123` running in the project root.
