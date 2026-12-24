# Design stack for book summaries

Every new or changed summary design follows these steps, in order, without being asked.
Invoke the skills with the Skill tool; do not work from memory of them.
`arabic-ready` and `diagram-design` come with this plugin.

| Step | Use | For |
|---|---|---|
| 1 | `templates/design-prompt.md` Part A | the book's own visual ideas (one lead, more where they help), checked against all earlier looks in `Memory/Books/INDEX.md`, written to `<book>/design/brief.md`, ending with the theme test (the design must show what the book is about with the title hidden) and following "Rich, not plain" (own scene per section, boxes as real objects, people with character, on paper too) |
| 2 | `frontend-design` | before any code: colour, type and layout plan, then reject whatever looks like a default |
| 3 | `impeccable` (mode: **Read**; read `reference/mode-read.md` and `reference/craft-floor.md`) | build the reading page on the shared kit: `python <skill>/scripts/prepare_book.py design <slug>` (paper, phone and worksheets already work; only the look is new) |
| 3a | `arabic-ready` (Arabic books) | right-to-left, letter shaping, mixed Arabic and English, fonts, SVG text. The voice stays Egyptian (`writing-style.md`), not its formal-Arabic default |
| 3b | `diagram-design` | every diagram: inline SVG in `figures.py`, with the helpers of `draw.py`, 640 wide so it fits a phone. Colours and fonts come from `brief.md`; skip its style-guide question and leave its style guide unedited |
| 4 | `dataviz` | only if the book has real numbers to chart |
| 5 | `canvas-design` | only for cover art, when the metaphor needs more than type and SVG |
| 6 | `python <skill>/scripts/build_book.py …` | first with `--sample N` (cover, contents, one section, its worksheet) for the user's yes; then the full build, which runs the gate (`check_design.py`: own look, lines through words, phone, right-to-left, impeccable's scan) and `check_book.py` (content, topics, printed pages, ink, contrast, offline) |
| 7 | `impeccable critique` on `<book>/design/qa/`: `drawings-*.png`, `pages-*.png` (paper), the PC and phone screenshots | judge it, fix, rebuild |
| 8 | `design:accessibility-review` (if the Design plugin is not installed: `impeccable audit`), then `impeccable polish` | last pass |

A diagram redrawn from the book keeps the book's own wording. Drawings you make yourself, and their captions, use the voice of `writing-style.md`. Each worksheet starts on a new printed page and fits on it. The PDF is printed at home, the HTML is read on a PC or a phone: design the cover and openers for both (`design-prompt.md`, "One source, two editions").

Finish `brief.md` with a `## Skills run` section: each skill used and the one thing it changed.

## Do not use for summaries

| Skill | Why |
|---|---|
| `theme-factory` | 10 preset themes; every book needs its own look |
| `brand-guidelines` | Anthropic's brand |
| `design-skills:design-elevation` | forces Tailwind tokens onto everything, so books converge on one look (it says it triggers on all visual work: skip it anyway) |
| `design-skills:design-systems`, `design:design-system` | one shared system is the opposite of a design per book |
| `ui-ux-pro-max` | app and SaaS catalogue; at most a lookup for an Arabic-capable font or a contrast rule |
| `web-artifacts-builder` | React app; the output is one HTML file plus print PDF |
| `superdesign`, `icon-generation` | external service or API key; content is sent to another company's servers |
| `algorithmic-art`, `design-skills:interaction-design` | one small interaction is enough; impeccable covers it |
| `design-skills:design-critique`, `design:design-critique` | impeccable critique is the single critic |
| `design:ux-copy`, `design-skills:ux-writing` | the voice comes from `templates/writing-style.md` |
| `design-ops`, `design-handoff`, `ux-research`, `ux-strategy`, `journey-mapping`, `user-research`, `research-synthesis` | product-team processes |
| design-clone skills (firecrawl, brightdata) | copy another site's look |

`doc-to-presentation` / `pptx` only when slides are asked for.
