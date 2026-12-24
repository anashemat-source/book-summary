<p align="center">
<picture>
<source media="(max-width: 600px)" srcset="images/hero-phone.png">
<img src="images/hero.png" width="100%" alt="Book summary. A whole book in. An illustrated study summary out, in your own voice. Three real pages of a finished summary: a worksheet, the cover and the start of a section.">
</picture>
</p>

<p align="center">
<a href="#two-workflows-one-map"><b>The map</b></a> &nbsp;·&nbsp;
<a href="#what-comes-out"><b>What comes out</b></a> &nbsp;·&nbsp;
<a href="#install"><b>Install</b></a> &nbsp;·&nbsp;
<a href="#your-first-book"><b>Your first book</b></a> &nbsp;·&nbsp;
<a href="#good-to-know"><b>Good to know</b></a> &nbsp;·&nbsp;
<a href="#help-test-it"><b>Help test it</b></a>
</p>

A **Claude Code skill and plugin that summarizes a whole book**: PDF, EPUB or scanned, in English or Arabic. It writes and designs a study summary that teaches the book to someone who has never opened it. It explains in full sentences, in **your** voice, and every book gets a look of its own. The plugin is called **molakhas-book-summary**: *molakhas* (ملخص) is Arabic for “summary”.

```
Summarize this book: C:/books/my-book.pdf
```

## Two workflows, one map

One book, two sessions. The first **writes the summary**, the second **designs it**. They are kept apart on purpose: the second session has not read the book, so it notices every sentence that only makes sense to someone who has.

<p align="center">
<picture>
<source media="(max-width: 600px)" srcset="images/map-phone.png">
<img src="images/map.png" width="100%" alt="A map drawn across an open book. Left page, workflow 1, the summary: your voice, prepare, read, plan, write, review. A bookmark marks the change of session. Right page, workflow 2, the design: exam, look, build, check, and then your finished book.">
</picture>
</p>

<details>
<summary><b>The same map in words</b></summary>

| | Workflow 1: the summary | |
|:-:|---|---|
| 1 | **Your voice** | Only once: you send a page you wrote yourself, and Claude learns how you explain things. |
| 2 | **Prepare** | The book becomes page pictures and searchable text, from scans too. |
| 3 | **Read** | Every page, in order. Each idea, term, exercise and table is listed. |
| 4 | **Plan** | How should this one book be taught? The test questions are written before the text. |
| 5 | **Write** | Full explanations, up to half of the book's length. Facts are compared with the page pictures. You approve one section before the rest. |
| 6 | **Review** | Two fresh agents: one compares the text with the book, one writes an exam from it. |

| | Workflow 2: the design | |
|:-:|---|---|
| 7 | **Exam** | Two more fresh agents: one answers from the summary alone, one marks. The goal is 90%. |
| 8 | **Look** | Colours, letters and pictures come from the book's own world. |
| 9 | **Build** | Drawings, worksheets and a colour cover. You approve a sample before the rest. |
| 10 | **Check** | Scripts test the content, the printed pages and the phone page. A book that fails is not delivered. |

</details>

## What comes out

Real pages from a finished summary of *As a Man Thinketh* by James Allen (public domain). It scored **96.9%** in its exam, with no failed question.

<p align="center">
<picture>
<source media="(max-width: 600px)" srcset="images/pages-phone.png">
<img src="images/pages.png" width="100%" alt="Four pages. A cover made for this book: a plant grows out of a head full of soil. A scene for every section: a gardener plants a seed. Drawings that explain: what to keep out of the mind and what to let in. Worksheets to fill in: a table and empty lines.">
</picture>
</p>

| You get | For |
|---|---|
| 🖨️ **A PDF** | printing at home: a colour cover, light pages that save ink |
| 📱 **One HTML file** | PC and phone, also without internet; you can type in the worksheets |
| ✍️ **A worksheet PDF** | printing extra copies |

## Install

**1. Add the plugin.** In Claude Code:

```
/plugin marketplace add anashemat-source/book-summary
/plugin install molakhas-book-summary@anashemat-source
```

**2. Get what it needs.**

| What | How | Needed |
|---|---|---|
| Windows with Microsoft Edge | not tried on Mac or Linux | always |
| Python 3.11 or later | `pip install markdown numpy pillow playwright pymupdf pypdf` | always |
| `frontend-design` skill | `/plugin install frontend-design@claude-plugins-official` | for the design |
| `impeccable` skill | `npx impeccable install`, and choose the global install | for the design; without it one design check is left out |
| Tesseract OCR | [download for Windows](https://github.com/UB-Mannheim/tesseract/wiki); for Arabic books the plugin fetches the Arabic data itself, once (12 MB) | for scanned books |

## Your first book

1. **Make an empty folder** for your books and open Claude Code in it.
2. **Say** `Summarize this book:` and the path. PDF (scanned or not), EPUB and HTML work.
3. **Send your voice.** Claude asks once for one or two pages you wrote yourself, about 300 words or more. An explanation, a post or a photo of your handwriting is fine. It shows you a short paragraph and changes it until it sounds like you.
4. **Start workflow 2.** When the text is ready, Claude gives you one line to paste into a new session.
5. **Open** `Finished books/`.

> [!TIP]
> No writing sample? Choose a plain, friendly voice, or the example voice that comes with the plugin (Egyptian Arabic). You can give your own page later.

## Good to know

> [!IMPORTANT]
> Use it on books you own, for your own study. Do not publish summaries of books under copyright without permission.

- **Privacy.** The files stay on your computer and nothing is published. Claude reads the pages, as with any file you give it. Two things are fetched: the book's two fonts, from Google Fonts, and once the Arabic reading data, from Tesseract's own GitHub page. Nothing of the book is sent there.
- **It uses a lot.** A whole book means long sessions and four agents, so expect it to take a good part of a usage limit.
- **Tried on** six Arabic books on psychology and self-help and one short English e-book. Novels, history, textbooks and recipes are planned for, but not tried.
- **Very short books** (under about 10,000 words) easily go over the limit of half their length, and then have to be shortened before the last check lets them pass.
- **The exam** is taken by an AI with the text open. It shows what the summary contains, not what a person will remember.

## Help test it

**Try one book you own, and tell us the first thing that went wrong.** Novels, history, textbooks and long English books are the ones nobody has tried yet.

- [**I tested a book**](https://github.com/anashemat-source/book-summary/issues/new?template=tested-a-book.yml): a short form, five minutes
- [**Ask a question**](https://github.com/anashemat-source/book-summary/discussions)
- [**How to help**](CONTRIBUTING.md): what to try, and how to change something

## Licence

MIT, see [`LICENSE`](LICENSE). It includes work of others, each with its own licence file:

- `skills/arabic-ready`: MIT, jubyuhanna-create
- `skills/diagram-design`: MIT, Cathryn Lavery

For Arabic books it fetches `ara.traineddata` from [tesseract-ocr/tessdata_best](https://github.com/tesseract-ocr/tessdata_best) (Apache 2.0). That file is not part of this repository.
