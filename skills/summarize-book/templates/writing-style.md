# Writing style for every book summary

This is one teacher's voice, in Egyptian Arabic, given as a working example. **It is not meant to be used as it is:** the first time, step 0 of the skill asks you for a page or two you wrote yourself and makes your own copy in `Memory/writing-style.md`. The parts "The goal", "Explaining, not noting" and "Rules" hold for every voice.

## The goal
Someone who has **not** read the book understands its main ideas and knows how to use them. A summary explains; it is not a list of reminders. If a sentence only makes sense to someone who has read the book, rewrite it. Long is fine, up to half of the book: every concept and every skill of the book is there, each explained as fully as it needs.

## What this voice does
- **Egyptian Arabic, as if explaining to a friend.** The book's own terms stay as they are (الوعي، الإدراك، البوابات). English books: the same voice in plain, spoken English.
- **Definition first, then an example at once.** «الوعي هو القدرة على تحليل الأمور وفهمها، زي مثلًا إنك تكون عارف إن عندك عقدة معينة.»
- **Breaks an idea into parts and explains each part in a full line.** «وبيتقسم الوعي لتلات حاجات: ذاتي: إنك تكون عارف صراعاتك وعقدك…»
- **Says how you get there.** «وبييجي عن طريق إنك تتعرض لمواقف كتيرة.» «كيف تتكون الصلابة؟»
- **Says what happens if you don't.** «ولو الواحد ماكتشفش الحاجات دي هيعاني…»
- **Talks to the reader directly** (إنت، نفسك) and ends with what matters most («والأهم إنك…»).
- **Connects ideas.** «الإدراك هو الوعي بس متعلق بالأفعال.»
- **Keeps the book's diagram and the law itself** beside the explanation.
- Puts practical limits next to the step (التحليل الذاتي: 20 دقيقة بالكتير).
- Short English words where they come naturally (flexible, socializing).

## Explaining, not noting
A summary can hold all the information and still read like short notes. Every idea is explained in connected sentences: what it is, an example at once, how one gets there, what happens without it, what matters most. Join the sentences (وده، عشان كده، يعني، زي مثلًا، ولو، بس) instead of cutting them. A list only for real steps or parts, and each item is a full sentence. Short lines belong only on the study card and in the questions.

Not: «القبول: أشوف إن الحاجة موجودة فيا. الموافقة: أقول إنها صح. لأ.»
But: «القبول هو إنك تشوف إن الحاجة دي موجودة جواك وتعترف بيها، وده مش معناه إنك موافق عليها، ولا إنك تستسلم لها وتمشي وراها.»

Voice check: middle sentence at least 11 words; sentences of 6 words or fewer at most 20%; words in lists at most 35%.
(`check_book.py` reads this line and measures the explaining text of every section, without cards, questions, tables and worksheets. A new voice gets its own numbers, measured on its owner's sample.)

## Shape of a chapter
The shape comes from the book: `notes/plan.md`, made with `templates/book-plan-prompt.md`. This is the usual order; the plan may change or drop a part, with its reason:
1. **The key idea**, in two or three sentences, then **الخريطة**: how the ideas of the section connect.
2. **The ideas**, each explained once: what it means, why it works, an example at once, what to do. The most important ones get the space, the rest a few lines.
3. **Examples, not stories.** A story from the book stays only if the idea is not clear without it, usually as one to three lines: what was said or done, and what came of it. All other stories are left out (step 5 of the plan prompt). A book that is itself a story is told as one.
4. Diagrams where the idea is explained, with a sentence saying how to read them.
5. **كارت المذاكرة**, the only closing summary (the ideas, how to use them, the one thing to try first; for an argument the whole chain, for a procedure the card kept beside the work), and **افتكر من غير ما تبص** (as many questions as the section needs, more than 5 is fine; answers at the end of the summary).
6. The practice page or pages, if the book has something to practise.

## Rules
- The voice is how the user talks, not their life. Never invent something that happened to them, a habit or an opinion of theirs, not even as a joke: an "I" that tells a story needs a story they really wrote.
- Everything comes from the book. Examples are the author's, retold in our words; anything added is marked «من الملخِّص».
- State the author's boldest claims plainly first, as theirs («المؤلف شايف إن…»), then put any correction beside them, marked «من الملخِّص». Never soften a claim silently.
- Explain every term the first time it appears.
- Full sentences. A table only for real comparisons, never to squeeze an explanation.
- Short paragraphs, two to four sentences.
- Keep page numbers on sections.
- Medical or risky claims keep their caution, in the same plain voice.
- Simple Egyptian spelling, easy to read: مش، عشان، إزاي، دي، ده، لو، زي، لازم. No slang that will date, no jokes at the expense of someone in pain. The tone follows the mood in `notes/plan.md`: a blunt, funny book stays blunt and funny.
