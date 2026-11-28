# Course website sources

These files generate `site/`: one website with all the course material, from the prerequisite stage up to the papers. Build it with:

```powershell
python web/build.py
python prerequisites/tools/check_site.py
```

Then serve it:

```powershell
python web/serve.py --open
```

This serves `http://127.0.0.1:8767`, and is the `course-site` entry in `.claude/launch.json`. Opening `site/index.html` straight from disk also works, but without speech. `site/` is git-ignored: never edit it by hand.

## Speak aloud (VoiceStudio)

Every page can be read aloud by the local VoiceStudio TTS in `E:\Tools`.
* **Context menu:** right-click the lesson text (or long-press, or press the Menu key) for *Read this page aloud*, *Read from here*, *Read this paragraph* and *Read the selection*. Shift + right-click keeps the browser's own menu.
* **Top-bar buttons:** 🔊 opens the same menu, and ⚙ opens the voice settings: voice templates filtered by language, gender, age, pitch, accent and use case (each with a sample), your own VoiceStudio voices, reading language, quality, speed, and what to read.

Speech needs three local servers:

```powershell
& 'E:\Tools\start-voicestudio.ps1'        # the engine, 127.0.0.1:3905
& 'E:\Tools\start-voicestudio-web.ps1'    # its web API, 127.0.0.1:3910
python web/serve.py                        # this site + the /tts proxy, 127.0.0.1:8767
```

How it fits together:
* **Same-origin proxy.** The page calls only `/tts/api/…` on its own server. `serve.py` forwards an allow-list of VoiceStudio-web routes to `VOICESTUDIO_WEB_URL` (default `http://127.0.0.1:3910`). It forwards no cookies, origin or referrer, and caps request bodies at 128 KB.
* **No fallback.** Without VoiceStudio the menu explains how to start it.
* **Pronunciation.** `assets/speak-lexicon.js` turns notation into words before sending, for example `u ⊨ v` → "u entails v" and `10⁻⁴` → "10 to the minus 4". Add entries there.
* **Side effect: templates become saved voices.** The first time a template is used, VoiceStudio-web saves it in VoiceStudio as a voice named "Web · ‹template›", which takes about 16 s once. The default voice, *The Librarian*, was already saved. Delete these voices with `& 'E:\Tools\VoiceStudio-web\.venv\Scripts\python.exe' -m voicestudio_web --forget-voices`.
* **Caching.** Parts heard once are cached by VoiceStudio-web, in `E:\Tools\VoiceStudio-web\data\audio`, so replaying is instant.

## What's here

| Path | What it is |
|---|---|
| `build.py` | the generator (standard library only). It copies the decks, PDFs and code files, renders every page and checks the result |
| `md.py` | a small, strict Markdown renderer for the subset the course files use, plus the `:::block` and `{{macro}}` extensions |
| `content.py` | **the course map**: stages, lectures, practice sets, papers, the four knowledge threads (stations by slide *title*), and the concept index |
| `guides/` | the only new prose, written in the professor's voice: lecture guides, stage introductions, checkpoints, practice and paper introductions, welcome letter, finale |
| `assets/` | `site.css` (design tokens, light and dark), `site.js` (tabs, slide deep links, progress, search, highlighting), `speak.js` (context menu, player bar, voice settings, playback with prefetch) and `speak-lexicon.js` (pronunciation) |
| `serve.py` | the local server: static files plus the allow-listed `/tts` proxy to VoiceStudio-web |

## Guide syntax

A lecture guide has five beats, and the build fails if one is missing: `:::puzzle`, `:::predict`, `:::callback` (not in B1), `:::build`, `:::aha`, `:::hold`.
* **Predictions and checkpoints** (`:::predict`, `:::check <thread>`) put a line `???` between the question and the revealed answer.
* **`:::aha <thread>`** draws the gold Aha card with that thread's badge.
* **Inline macros:**
  * `{{slide | Slide title}}` links to a slide of the current lecture, `{{slide b2 | Slide title}}` to one in another lecture;
  * `{{lecture u2}}`, `{{paper p1}}`, `{{practice graduate}}`, `{{code path/to/File.lean}}` and `{{thread formula}}` link to or badge those items.

Slides are always named by title. A renamed slide fails the build with a message naming the link to fix; reordered slides need no change.
