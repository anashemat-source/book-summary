# Book summary

A Claude Code plugin. Turns a whole book into an illustrated study summary with worksheets, written in your own voice from a sample you give once, and tested by an unbiased review and an exam. A reader who never opens the book should learn it from the summary alone.

## Install

In Claude Code:

```
/plugin marketplace add anashemat-source/book-summary
/plugin install book-summary@anashemat-source
```

On Claude Code 2.1.275 or later, one line does both:

```
/plugin install book-summary --marketplace anashemat-source/book-summary
```

Then get what it needs:

- **Windows** with Microsoft Edge, and **Python 3.11 or later**. Not tried on Mac or Linux.
- The Python packages: `pip install markdown numpy pillow playwright pymupdf pypdf`
- [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki), only for scanned books. The Arabic data comes with the plugin.
- Two design skills:
  - `frontend-design`: `/plugin install frontend-design@claude-plugins-official`
  - `impeccable`: run `npx impeccable install` and choose the global install, so that the design check finds it. Without it that one scan is left out.
- Internet once for each book, to fetch its two fonts from Google Fonts. Nothing of the book is sent there. Claude itself reads the pages, as with any file you give it.

## Use

Make an empty folder for your books, open Claude Code in it, and say:

```
Summarize this book: C:/books/my-book.pdf
```

PDF (scanned or not), EPUB and HTML work. A book takes two sessions: the first reads and writes, the second designs and checks. Claude tells you what to say to go on. The finished files land in `Finished books/`.

### First time: give it your voice

Before the first book, Claude asks you for **one or two pages you wrote yourself** (about 300 words or more: an explanation, notes in full sentences, a post, even a photo of your handwriting). From them it writes `Memory/writing-style.md` in your book folder, shows you a short paragraph, and changes it until it sounds like you. Every summary after that is written in your voice. You do this once; change the file whenever you like.

Without a sample, the summary uses a plain voice or the example voice that comes with the plugin (Egyptian Arabic), and it will not sound like you.

## What it does

1. Turns the book into page pictures and searchable text, and reads every page.
2. Plans how this book should be taught: no fixed format.
3. Writes the summary, up to half of the book's length, with facts compared with the page pictures.
4. Four fresh agents test it: one compares it with the book, one writes an exam from the book, one answers from the summary only, one marks. Goal: 90%.
5. Designs a look made for this book, with drawings, worksheets, a colour cover, a PDF to print and a page for PC and phone.
6. Checks content and design by script. A book that fails is not delivered.

## Limits

- Tried on six Arabic books on psychology and self-help, and one short English e-book (public domain). Novels, history, textbooks and recipes are planned for, but not tried.
- Made for full-length books. A very short one (under about 10,000 words) easily goes over the limit of half its length, and then has to be shortened before the last check lets it pass.
- A whole book takes long sessions and four agents, so it uses a lot of a usage limit.
- The exam is taken by an AI with the text open. It shows what the summary contains, not what a person will remember.
- Use it on books you own, for your own study. Do not publish summaries of books under copyright without permission.

## Licence

MIT, see `LICENSE`. It includes work of others, each with its own licence file:

- `skills/arabic-ready`: MIT, jubyuhanna-create
- `skills/diagram-design`: MIT, Cathryn Lavery
- `skills/summarize-book/scripts/tessdata/ara.traineddata`: Apache 2.0, unchanged from [tesseract-ocr/tessdata_best](https://github.com/tesseract-ocr/tessdata_best)
