# Studio

Everything on the profile page is made here.

| To change | Edit | Then run |
|---|---|---|
| The chrome P and the bubble O | `letters.html` (two shaders) | `node studio/letters.mjs` |
| The A, U, L and Glint's full stop | `letters-svg.py` | `python3 studio/letters-svg.py <bold font file>` |
| The project screenshots | new captures in `studio/shots/` (not in git) | `python3 studio/compose.py` |
| The daily question | `../data/lessons.json` (right answer first) | nothing, it updates every morning |
| The pull request chart | `../scripts/update.mjs` | `GITHUB_TOKEN=$(gh auth token) node scripts/update.mjs` |

`letters.mjs` needs `playwright-core`; set `PLAYWRIGHT=/path/to/playwright-core/index.mjs` if it isn't installed here. The Python scripts need Pillow and fontTools.

Take dashboard captures from Mercury's demo preview (`node dev/app-preview.mjs`), never from a real journal.
