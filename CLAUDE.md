# נוגה והקשת האבודה

A Hebrew reading and writing game with nikud for a 5-year-old, with a unicorn. The owner writes in Hebrew: answer in Hebrew.
The game is one page, `index.html`: no build step, no framework, voice clips and font embedded as base64. It also runs alone, without the files beside it.
Beside it, only for installing and offline play: `sw.js`, `manifest.webmanifest`, `icons/` (drawn by `tools/icons.py`). After any change to the page, run `python3 tools/release.py`, or installed copies will not get it; `tests/pwa.py` fails if you forget.

## Plan
`PLAN.md` (Hebrew) is the development plan: 8 stages in order, each with goal, tasks, exit criterion and risks. Read the current stage before working, do not start a stage before the previous one meets its criterion, and tick tasks and update the status table as you go. Items marked **החלטה** need the owner's answer.

## What the owner asked for
- Teaches reading and writing, very appealing to small children, unicorns.
- In "שומעים", a wrong cookie says only its own sound, never the target again. A separate button, "לשמוע שוב", repeats the target.
- She does not want to record voices herself.
- The voice must sound like real Hebrew. Two earlier voices were rejected or failed: the app's own TTS, and MBROLA hb2 (robotic). Do not go back to them.

## The game
Screens: אותיות (learn), שומעים (feed), קוראים (read), בונים (build), זיכרון (memo), כותבים (write), משפטים (sent, opens in world 2), אלבום (album).
Six worlds, one more every 3 stars. Letters: א ב ג ד | ל מ | י ס | ש ת נ ה | ר פ | hiriq. Vowels: kamatz/patah, then hiriq.
Data in the script: LET (letters, strokes), W (words), SENT (sentences), EX (letter cards), PIC (SVG pictures), WORLD, WEAR.
Words use only letters and vowels their world has taught (`all.py` checks). `LIKE` lists pictures a child could confuse, such as גג and בית: they never share a question. Add to it when adding pictures.
Progress is in localStorage under `noga1`. Keep that key and its fields. A new field goes in `EMPTY` and in `clean`, which checks backups before they are restored.
Alef and he sound alike in speech, so they never appear together in one question (`soft`).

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
- Stage 2 is done: the owner approved all the clips on 2026-12-25. 30 words were added after that (48 in total); the owner has not heard those yet.
- Stage 3 is next: worlds 7 to 12, see `PLAN.md`. Almost every familiar word the current letters allow is already in.
- Publishing: public repo `saharhasonai-source/noga-rainbow`, branch `main` (local branch `public`), chosen by the owner on 2026-12-25 (not Netlify, not Claude). GitHub Pages serves `main` from the root once the owner turns it on in Settings, Pages; the address is then https://saharhasonai-source.github.io/noga-rainbow/. Every push to `main` changes the live game, so run the tests first. Keep the address: progress is saved per address. Never push the older local branches, their commits carry the owner's name and email. Commit as Claude, not as the owner.
- The code assumes 6 worlds and two vowels (`a`, `i`) in several places: `open`, `lvl`, `keysOf`, `feed`, `ownKey`, `marks`, `snd`.

## Tests
`pip install playwright`, Google Chrome installed, then `python3 tests/run.py` (about 2 minutes). It starts its own server on port 8123, runs everything at once and exits 1 on any failure. `SEED=7` changes the random draws; `run.py all cut` runs only those scripts.
`q.py` and `n.py` play every game (a part can run alone, for example `n.py sent`), `cap.py` measures real sound output, `cut.py` checks interrupted sounds, `b.py` checks small phones, `pwa.py` checks offline play, updates and backup, `all.py` checks the data: clips, timings, pictures, strokes, and that each card's word starts with the card's letter and sound.
To run one script by hand, start it from `tests/` with `python3 -m http.server 8123` running in the project root.
