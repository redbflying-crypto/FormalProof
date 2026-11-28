# Hand-over: teaching materials for three papers on AI and formal proof

*Status as of 2026-11-28. Everything lives under `E:\Formal Proof\`. The folder is a git repository (branch `main`), published at https://github.com/redbflying-crypto/FormalProof; see §5.3. All the material can be browsed as one course website; see §3 and §5.8.*

## 1. What this project is

The starting point was the three papers cited in `Research papers.txt`:

| # | Paper | arXiv |
|---|---|---|
| 1 | Acar & Goldweber, *Safe Autoformalization: Sufficiency and Necessity with Entailment Graphs* | 2611.31571 |
| 2 | Milikić, Đurić & Kunčak, *Verified Proof Refactoring with Codex and Qwen* | 2611.31762 |
| 3 | Tekriwal et al., *AI-Assisted Auto-formalization for Trustworthy Scientific Computing* | 2611.31033 |

Around those papers we built course material at three levels:
* an introduction to Lean 4;
* the background needed *before* reading the papers, in beginner, compact and graduate versions.

All Lean code is core Lean 4.36.0 with no Mathlib, so each project builds in about a minute.

## 2. What exists, by audience

| Folder | For | Contents |
|---|---|---|
| `papers/` | everyone | the 3 PDFs, `README.md` (index), `SUMMARIES.md` (one-page summary of each paper plus a cross-paper synthesis) |
| `lecture/` | undergraduates new to proof assistants | **Intro to Lean 4**: 2 × 60-min decks, notes, exercises, solutions; Lake project `lean-intro/`; `extras/MathlibTaste.lean` (needs Mathlib, not built). Built in a separate session; see its `README.md`. |
| `prerequisites/beginner/` | undergraduates with no logic background | **2 × 60-min lectures**: *When is a formula right?* (30 slides) and *Machines that check, machines that guess, numbers that round* (35 slides), each with full notes |
| `prerequisites/` (top level) | students who know some logic | **Compact 1 × 90-min lecture**: `slides/prereq.html` (43 slides), `notes.md`, `exercises.md` (A1–A11, B1–B10), `solutions.md` |
| `prerequisites/graduate/` | first-year graduate students | **2 × 90-min lectures**, each with a 60-min cut in its notes: *Specifications as a lattice* (34 slides) and *Trust, search and finite precision* (32 slides). Plus `problems.md` (P1–P12, L1–L6, mini-projects M1–M5) and `solutions.md`. |
| `prerequisites/prereq-lean/` | shared by all prerequisite versions | Lake project. Library `Prereq` (beginner/compact files plus `Prereq/Graduate/*`) and a separate library `Unsound` (see §5). |
| `prerequisites/tools/` | maintainers | verification tools: slide-code cross-check, browser overflow check, graduate numbers (see §5.2) |
| `web/` | maintainers | **Course website sources**: `build.py` (generator), `md.py` (Markdown renderer), `content.py` (course map, the four knowledge threads, concept index), `guides/*.md` (the professor-voice pages), `assets/` (CSS and JS). See `web/README.md`. |
| `site/` | students | **The generated website** (git-ignored; rebuild with `python web/build.py`). Open `site/index.html`. |
| `prerequisites/smt/` | shared | `entailment.smt2` (compact/beginner), `eg_build.py` (graduate: builds the Entailment Graph and runs both frontier searches with Z3), `cores.smt2` (unsat cores) |

**Homework mapping:**
* Beginner L1: A1–A7, B1–B6.
* Beginner L2: A6, A8–A10, B7–B8 (A11, B9, B10 optional).
* Graduate L1: P1–P6, L1–L5.
* Graduate L2: P7–P12, L6, plus one mini-project.

Every notes file has the same structure: objectives, timing plan, cuts for running late, set-up checklist, slide-by-slide notes, likely questions.

## 3. How to run things

**Slides.** Open any `slides/*.html` in a browser. Keep `deck.css` and `deck.js` next to the HTML; each folder has its own copy, because the beginner and graduate copies add styles.
* Keys: ← → navigate, **F** fullscreen, **T** theme, **P** print/PDF.
* `#12` in the URL jumps to slide 12, but only on a fresh load.

**Course website.** Rebuild, then serve it:

```powershell
python web/build.py
python prerequisites/tools/check_site.py
python web/serve.py --open
```

`site/index.html` also opens straight from disk, but without speech.

**Speak aloud.** Every page can be read aloud by the local VoiceStudio TTS (`E:\Tools`):
* right-click the text, or use the 🔊 button in the top bar;
* the ⚙ button opens the voice settings: templates by language, gender, age, pitch and accent, your own voices, quality and speed.

Start `E:\Tools\start-voicestudio.ps1` and `E:\Tools\start-voicestudio-web.ps1` first. `web/serve.py` proxies the page's `/tts/api/…` calls to VoiceStudio-web. Details and the one side effect (each template you use is saved in VoiceStudio as "Web · ‹template›") are in `web/README.md`.

For a local server, `.claude/launch.json` defines three:

| Name | Port | Serves |
|---|---|---|
| `lecture-slides` | 8765 | `lecture/` |
| `prereq-slides` | 8766 | `prerequisites/` |
| `course-site` | 8767 | `site/` (the course website), via `web/serve.py`, with the speech proxy |

**Lean.** Install elan and run:

```powershell
cd "E:\Formal Proof\prerequisites\prereq-lean"
lake build
```

Expected result: success, with only intentional `sorry` warnings:
* 1 in `Specs.lean`;
* 7 in `Exercises.lean`;
* 6 in `Graduate/Problems.lean`.

From Git Bash, first run `export PATH="$HOME/.elan/bin:$PATH"`. `lecture/lean-intro/` builds the same way, with 16 intentional `sorry` warnings, all in `LeanIntro/Exercises.lean` (re-checked 2026-11-27).

**Z3.** Installed with `pip install z3-solver` (Z3 5.4.1). `z3.exe` is **not on PATH**:

```powershell
& "$env:USERPROFILE\.pyenv\pyenv-win\versions\3.11.9\bin\z3.exe" prerequisites\smt\cores.smt2
```

`eg_build.py` runs with the same Python: `python prerequisites\smt\eg_build.py`.

## 4. Verification status

Checked:
* **Build:** all three Lean libraries (`Prereq`, `Unsound`, `LeanIntro`) build with Lean 4.36.0.
* **Quoted outputs:** every `#eval` / `#print axioms` output quoted on a slide or in notes was copied from a real build. Every Z3 output was copied from a real Z3 5.4.1 run, and the expected outputs are recorded as comments in the source files.
* **Slide code:** a script confirmed that every Lean line on the beginner, compact and graduate decks exists in the sources. It ignored trailing comments and the deliberate `...` placeholders on beginner Lecture 2's "Statement vs proof" slide.
* **Layout:** all prerequisite slides (43 compact, 65 beginner, 66 graduate) were checked in a browser for overflow.
* **Computed numbers:** the numbers on the graduate slides were computed by script:
  * the Wilson intervals;
  * the step counts (Jacobi ≈ 557, Chebyshev bound ≈ 82);
  * the speculative-decoding factors;
  * the P8 and P11.3 answers.

* **Course website (2026-11-28):**
  * `web/build.py` succeeds: 56 pages, 62 thread stations, and every slide title resolves to exactly one slide;
  * `check_site.py` passes: 3,451 internal links and anchors resolve, and the 15 copied deck files are byte-identical to their sources. A planted broken link, a bad slide number and a missing anchor were all reported;
  * browser checks at desktop width and at 375 px, light and dark: no horizontal scroll; tabs, slide deep links, solution reveals, the PDF viewer, search, and progress kept across reloads all worked;
  * `file://` was checked structurally only: every reference is relative and nothing uses `fetch`. The browser pane can't render local files with their assets.

Not machine-checked:
* the written proofs in `graduate/solutions.md` (P1–P12);
* the pseudo-Lean in compact exercise A11;
* `lecture/extras/MathlibTaste.lean`;
* the B9 answer, which was checked by a brute-force script only.

## 5. Things a successor must know

1. **`Unsound` proves `False` on purpose.** `prereq-lean/Unsound/NativeDecide.lean` uses `native_decide` with `@[implemented_by]` to prove `False`. This illustrates why Paper 2 bans these features (graduate Lecture 2, slide 7).
   * It is a separate Lake library, so `import Prereq` stays consistent.
   * Never import `Unsound` elsewhere.
   * `lake build` still checks it because it is a default target.
2. **Re-run the checks after every edit.** `prerequisites/tools/` holds the verification tools; see its `README.md`.
   * `check_code.py`: slide code against the sources, plus `<div>` balance, for all 7 decks.
   * `check_overflow.js`: paste into the browser console on a deck.
   * `graduate_numbers.py`: recomputes every derived number in the graduate material.
   * `check_site.py`: crawls the built website (§5.8) for broken links, anchors, slide links and deck copies.

   On 2026-11-27, the first three passed on every deck: 466 code lines, 225 slides. On 2026-11-28, `check_site.py` passed and `check_code.py` still reported 0 problems.
3. **Version control.** The folder is a git repository (branch `main`). `.gitignore` excludes the `.lake/` build folders, `__pycache__/`, `.claude/settings.local.json` and the generated `site/`. Everything else, including the three paper PDFs, is tracked.
   * **Remote.** `origin` is the public repository https://github.com/redbflying-crypto/FormalProof, whose `LICENSE` is MIT.
   * **The PDFs.** They were published deliberately, but they remain the authors' work under their arXiv licences; the MIT licence does not cover them. If an author objects, untrack `papers/*.pdf`; `papers/README.md` has the arXiv links.
4. **The papers are arXiv v1 preprints.** `SUMMARIES.md`, and every number quoted from the papers on the slides, refer to v1. Re-check them if a new version appears.
5. **Two versions of the running example tell different stories, intentionally.**
   * The beginner and compact material uses a propositional one-request model, where the defence-in-depth residue is `(true, false, false)`.
   * The graduate `eg_build.py` uses first-order candidates. Z3 finds a two-request model where the intent holds but neither candidate does.

   The graduate notes explain the difference (slide 25, Problem P5). Keep both.
6. **Floating-point output is printed in scientific notation on purpose.** `#eval` of a `Float` shows 6 decimals, so the numerics files print through the `sci` helper in `Numerics.lean`.
7. **Shared slide engine.** Each deck folder has its own copy of `deck.js` and `deck.css`. A fix to the engine has to be copied to `lecture/slides`, `prerequisites/slides`, `beginner/slides` and `graduate/slides`.
8. **The course website is generated; never edit `site/` by hand.**
   * **Sources of truth.** The decks, notes, practice sets and papers are rendered or copied unchanged. The only new prose is `web/guides/*.md`.
   * **Knowledge threads.** `web/content.py` defines four threads, each a list of *stations*. A station names a lecture and a slide **title**, not a slide number, so reordering slides updates every link automatically. If you **rename** a slide, the build fails and names the station or guide link to update. This is intentional.
   * **Structural checks.** The build also checks the knowledge arc:
     * every lecture guide has its beats (puzzle, predict, build, callback, aha, hold);
     * every checkpoint has one question per thread;
     * every thread has a station in each stage.
   * **Fonts.** They come from Google Fonts, with system fallbacks, so the site still looks right offline.

## 6. Suggested next steps

| Priority | Task |
|---|---|
| Medium | Have two or three students use the website for one stage, and refine the guides, predictions and checkpoint questions from what confuses them. |
| Medium | Dry-run each lecture against its timing plan; the plans are estimates and haven't been tested in a classroom. |
| Medium | Mini-project M2 (full Theorem 24 over Mathlib's `BooleanAlgebra`) would also give the graduate course a Mathlib-based companion. |
| Low | Export PDFs of the decks (**P** in the browser) for students who can't run HTML. |

## 7. Where to start reading

1. `site/index.html` (after `python web/build.py`): the whole course as students see it, including the journey map.
2. `papers/SUMMARIES.md`: ten minutes for the big picture.
3. `prerequisites/README.md`: the map of all prerequisite versions, the syllabus and the verification details.
4. The notes file for whichever lecture you will teach next.
