# Profile design and maintenance

The GitHub profile for **CiberOfc** (Ciby). This document is for whoever edits it next, human or agent. Read it before you change a picture, a colour or a sentence.

## The idea

The profile is an extension of [ciby.dev](https://ciby.dev), not a README template. Ciby.dev shows the same noticeboard in four hand-drawn worlds: **Deep, Forest, Space and The Archive**. The profile borrows that system:

- **The banner follows GitHub's theme.** Dark themes get *Deep* (sonar, caustic light, a distant whale). Light themes get *The Archive* (warm paper, registration marks, a line diagram). The layout, wordmark and copy are identical in both, so the identity survives the switch.
- **Each project is one world.** Ciby.dev is Forest (its home world), CibyOS is Space (Ciby.dev's "Mission control"), Ciby Notes is The Archive as a notebook page, and RollBound is Deep. Each plate carries its own background, so it reads the same on light and dark GitHub.
- **Each world keeps its CibyOS typeface** (see `tools/build_assets.py`): Deep = Newsreader, Forest = soft Fraunces, Space = Instrument Serif, Archive = sharp Fraunces with IBM Plex Mono. The wordmark is Fraunces in every world. The italic "voice" (taglines, the footer) is Newsreader Italic.
- **The kickers are Ciby.dev's own labels**: *The building grounds* (Forest), *Mission control* (Space), *Project index* (Archive), *Observation deck* (Deep).
- **The drawings are Ciby.dev's**: the whale, frond and sea floor (`DeepDecorations.jsx`), the sprig, mushroom and sleeping cat (`Decorations.jsx`), the constellation, stars and planet (`CosmicDecorations.jsx`), and the registration marks and diagram (`ArchiveDecorations.jsx`), all in the CibyOpsV2 repository. Reuse them; don't add unrelated clip art.
- **Footer**: Ciby.dev's line *made room for the little things*, with the sleeping cat.

What was left out on purpose: technology badges, contribution graphs and snakes, follower and star counters, typing animations and third-party stats cards. The toolbox is one quiet line of text.

## Honesty rules for the copy

- Status words are real states: **live** (Ciby.dev), **private** (CibyOS), **in development** (Ciby Notes), **paused** (RollBound, as ciby.dev lists it). Update them when they change.
- CibyOS is private. Never add its address, hosting provider, server details or screenshots of its data.
- Describe only what is in a public repository or already public on ciby.dev. "Also on the workbench" names only projects ciby.dev already lists publicly.
- The RollBound readout *Five of a kind ×10* is the real multiplier in `ReplicatedModules/Shared/ComboEvaluator.luau`. If the code changes, change the plate.
- No invented numbers, achievements or years of experience.

## Files

```
README.md                    the profile itself
assets/*.svg                 GENERATED. What GitHub shows. Never edit by hand.
src/*.svg                    hand-written sources for every asset
tools/build_assets.py        builds assets/ from src/ and embeds font subsets
tools/fonts/                 OFL fonts copied from CibyCore's @fontsource packages, with licences
tools/requirements.txt       fonttools + brotli, only for rebuilding assets
scripts/update_journal.py    refreshes the release-journal block in README.md
scripts/test_update_journal.py
.github/workflows/journal.yml  daily run of the updater
tools/preview/               local preview: GitHub render + GitHub's SVG headers
```

| Asset | World | Used for |
|---|---|---|
| `banner-deep.svg` / `banner-archive.svg` | Deep / Archive | header, dark / light theme |
| `world-forest-cibydev.svg` | Forest | Ciby.dev plate |
| `world-space-cibyos.svg` | Space | CibyOS plate |
| `world-archive-cibynotes.svg` | Archive | Ciby Notes plate |
| `world-deep-rollbound.svg` | Deep | RollBound plate |
| `footer-deep.svg` / `footer-archive.svg` | — | footer, dark / light theme |

## Changing a picture

1. Edit the file in `src/`. Text is real `<text>`, so copy changes are edits to the source.
2. Rebuild:
   ```
   python -m venv .venv && .venv/Scripts/pip install -r tools/requirements.txt   (once)
   .venv/Scripts/python tools/build_assets.py
   ```
3. Preview (below), then commit both `src/` and `assets/`.

Source contract, enforced by the build:

- The root `<svg>` has `data-fonts="..."` listing keys from `FONTS` in `build_assets.py`. Its `<style>` has a `/*FONTS*/` marker. CSS uses the family names from `FONTS` (`'Ciby Display'`, `'Ciby Voice'`, ...).
- Only characters inside `<text>` are embedded. A character the fonts don't contain fails the build. Arrows (→ ↗) and maths symbols (∫) are not in these Latin subsets, so draw them as paths, as the integral sign on the Ciby Notes plate is.
- The build strips author comments and whitespace between tags. Don't rely on spaces between `<tspan>` elements.

## Rules GitHub imposes (verified)

- **Never wrap a `<picture>` in a link.** GitHub wraps every README image in its own link; inside an outer `<a>`, the parser splits the anchors and the `<img>` ends up outside the `<picture>`, so the dark banner never shows. This happened in the first draft and was caught through GitHub's Markdown API.
- **Fonts must be embedded.** Images load through `<img>`, which never fetches web fonts. GitHub serves repository SVGs with `Content-Security-Policy: default-src 'none'; style-src 'unsafe-inline'; sandbox`. The embedded data-URI fonts and CSS animations were checked under exactly that header (`tools/preview/serve.py`) in Chromium. Not yet checked in Firefox or Safari.
- **No scripts, no external requests** inside the SVGs. Everything is inline: CSS animations only.
- **CSS `transform` replaces an SVG `transform` attribute.** Put animated transforms on an inner `<g>` that has no `transform` attribute.
- **Motion** must stay slow and subtle, and every SVG has `@media (prefers-reduced-motion: reduce)`, which stops all animation and leaves a complete still frame. Draw-on effects use `animation-fill-mode: backwards`, so the resting state is the finished drawing.
- Light/dark switching uses `<source media="(prefers-color-scheme: ...)">`. GitHub's `<themed-picture>` maps that to the viewer's GitHub theme.
- Plates sit two to a row at `width="49%"`. On a 390px phone each plate is about 160px wide: titles stay readable and the small text becomes decoration. That is why each project's full description is also in Markdown under the grid, and in the image's `alt`.

## The release journal (the only automation)

`scripts/update_journal.py` reads the public endpoint `https://ciby.dev/api/releases` and writes the three newest **published** entries (date and title) between `<!-- journal:start -->` and `<!-- journal:end -->`. It uses only the standard library.

- Titles are cleaned: one line, at most 72 characters, HTML and Markdown escaped, so a journal entry cannot inject markup into the profile.
- If the fetch fails, the JSON is malformed or the markers are missing, the script exits 1 and **does not touch README.md**. The profile keeps its last good entries and the failed run is visible in the Actions tab.
- The workflow runs the unit tests first, then the updater, and commits only when the block changed. It runs daily at 06:23 UTC and on demand (*Actions → Release journal → Run workflow*).
- GitHub disables scheduled workflows after 60 days without repository activity. If the journal stops refreshing, re-enable the workflow in the Actions tab.
- `actions/checkout@v4` is referenced by tag. Pin it to a commit SHA if you want stricter supply-chain hygiene.

Run the tests locally with `python -m unittest discover -s scripts`.

## Previewing before you push

```
python tools/preview/render.py        # renders README.md through GitHub's own Markdown API (document mode)
python tools/preview/serve.py 8766    # serves the repo; SVGs get GitHub's raw-host headers
```

Open `http://127.0.0.1:8766/tools/preview/profile.html?theme=dark` (or `theme=light`). It shows the rendered README inside an approximation of the profile page, at GitHub's widths, and picks the themed picture the way GitHub does. `assets.html?a=banner-deep,world-...` shows single assets on both backgrounds. Only `rendered.html` is git-ignored. After publishing, check the real profile on desktop and phone, in both themes.

## Keep it Ciby

Before adding anything, ask what it is for. A new project gets a world plate only if it is public or already public on ciby.dev. Use one of the four worlds, its typeface, its kicker and its drawings. A new section should be text unless a picture says something text can't. If the only new thing is a colour, it isn't finished yet.
