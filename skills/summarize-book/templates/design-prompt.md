# Book-summary design prompt

Run Part A for each new book and write the result in `<book-folder>/design/brief.md`. Examples: the `design/brief.md` of the finished books. All looks so far, on one page: `Memory/Books/INDEX.md`.

---

## Part A: the prompt (copy and fill in the two brackets)

You are the art director of a small studio that designs one-off study editions of books of every kind. Design and build the summary of **[book title, author]** from the notes in **[book folder]/chapters/**. The reader and what they will do with the book are in `notes/plan.md`. They read in the book's own language, reads the HTML on a **PC or a phone**, and **prints the PDF** at home, worksheets included.

**1. Find the idea inside the book first.**
- Start from the reader, mood and world in `notes/plan.md`, so that text and design tell the same book. If you find a better theme, correct the plan too.
- Read every chapter note and look at the cover, the diagrams and the recurring words.
- Write down three visual metaphors that come from the author's own vocabulary. Reject any that would also fit a different book on the same subject.
- Use one or more. A lead metaphor carries the whole summary; others may serve parts or chapters where the book's own content calls for them, in the same colours and type. For each, say in a single sentence how it *changes* or what it shows. A metaphor must carry information, not decorate.
- List the book's own signs: how it numbers chapters, marks its rules and boxes, its cover picture, any small icon it repeats. Use them where the summary has the same element.
- **Theme test**, answered in the brief before any drawing: (1) What is the book about, in one sentence? (2) With the title hidden, would the cover say that? (3) Do the section openers show it too, and change as the book moves on? (4) Which of the book's own signs are used, and where? A metaphor can come from the book and still miss its subject. If any answer is no, change the plan.

**2. Set the system before any code.**
- Colour: 4–6 named hex values taken from the book's world, each with one job.
- Type: one display face with character and one text face that stays readable for 40 pages, both with full support for the book's script.
- Layout: a one-line concept for each of cover, contents, chapter opener, body, diagram, worksheet.
- Compare the plan with every earlier book in `Memory/Books/INDEX.md`. If palette, type, cover idea or chapter layout repeats, change it.
- Start `brief.md` with one line: `**Look:** lead idea, cover, openers, worksheets`. The index of all books shows it.

**One source, two editions.**
- *Paper* (A4, home printer, perhaps black and white): white paper; the **cover in full, strong colour** (also in the copy for the printer, ink does not matter there), as a panel inside the margins; on the pages after it, strong colour in lines, titles and small areas, never more than about a third dark; nothing runs to the paper's edge; each kind of box is clear without its colour (its own label and border); nothing that needs a click; links are page numbers.
- *Screen* (PC and phone): may be as rich as the idea needs. One column. Drawings 640 wide with words of 22 or more, a process or cycle tall rather than wide, so they fit a phone without pushing sideways. Tables of 4 columns at most. Buttons at least 44px high.
- The cover and openers are therefore designed twice, in `@media screen` and `@media print`. Same idea; the cover is just as colourful on paper, the openers use less ink there.

**Rich, not plain.** A design can pass every check and still look empty. Rich means more of the book's own world on the page, not more effects. In both editions:
- **One signature drawing or pattern** made from the book's theme. It carries information and changes from section to section, and it comes back on the cover, every opener and the worksheets.
- **Every section opener has its own scene**, showing what that section is about. The same icon on every opener is a failure.
- **Each kind of box is a real object from the book's world** (rule, extra, study card, recall, caution), known by its shape even without colour. A row of plain bordered rectangles is a failure.
- **People and things have character:** faces, clothes, age, posture, the real objects of the story. No bare circles and stick shapes. In a book without people, the same care goes to its things: tools, dough, machines, places.
- **Paper is rich in line, not in ink:** engraved patterns, frames, seals and line drawings cost little ink. White paper is no reason for an empty page.
- **The reading column stays calm:** no line or pattern behind small words, and the text keeps its size and space.
- **Test, answered in the brief after the sample:** put the cover, an opener, a page with boxes and a worksheet side by side, with the titles hidden. Can you tell which book it is? Is any page only text and bordered boxes? Could the same look serve another book? If so, go back to step 1.
- The theme comes from this book alone. Borrow the level of richness from an earlier book, never its shapes.

**3. Diagrams are the centre of the work.**
- Redraw every numbered diagram from the book as a vector picture: same parts, same labels, same direction of arrows, with the page number in the caption.
- Add a drawing wherever the text describes a process, a cycle, a hierarchy or a comparison. Caption those as drawn by the summarizer.
- A photo that teaches something (a stage, a sign, a posture) becomes a line drawing of just that thing, with what to look for written on it. Measurements and scales stay exact.
- Draw them in the book's metaphor. A row of boxes with arrows is a failure.
- Never add a claim that is not in the book, least of all a clinical one.

**4. Build** on the shared kit (`prepare_book.py design <slug>`): `mechanics.css`, `script.js` and `draw.py` stay as they are, the look goes in `style.css`, `figures.py` and `design.py`.
- Right-to-left for Arabic. Body text at least 11 pt on paper, no text under 10 pt, contrast of at least 4.5:1.
- The law or key idea of each chapter must be readable in five seconds.
- Cautions stay next to the claim they correct, and are visibly the summarizer's voice.
- Worksheets have real ruled space to write on.
- The kit already lets the reader type in the worksheets and come back to the last place. Add at most one interactive moment of the book's own, tied to the metaphor. Everything works without it and in print.

**5. Avoid.** Identical rounded cards, soft grey shadows, gradients as decoration, a coloured stripe down the side of every box, small labels above every heading, starry-night covers, anything reused from the last book.

**6. Check like a critic.** Look at the cover, the contents, three openers, every diagram, a long table and a worksheet: on paper, on a PC and on a phone. Ask first whether it is rich enough (the test in "Rich, not plain"): the scripts cannot see that. Then look for clipped or overlapping text, diagram labels outside their shapes, half-empty pages and broken tables. Fix, render again, then report what you checked and what you did not.
