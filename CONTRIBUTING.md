# Help make it better

The most useful thing you can do takes one book: **try it, and tell us the first thing that went wrong.**

## Test a book

1. Install the plugin, see the [README](README.md#install).
2. Choose a book you own. A short one of 100 to 200 pages is a good start.
3. Go as far as you like. Stopping halfway is a result too.
4. Fill in [I tested a book](https://github.com/anashemat-source/book-summary/issues/new?template=tested-a-book.yml).

A whole book uses a lot of a usage limit. Testing only the first section already helps: Claude stops there and waits for you.

## What nobody has tried yet

| Try | We want to know |
|---|---|
| A novel or a book of stories | Is it told as a story, or cut into lessons? |
| A history book | Are dates, names and causes right? |
| A textbook | Do definitions, formulas and exercises survive? |
| A cookbook or a manual | Could you follow it with the book closed? |
| A long English book | Does it still sound like you after 300 pages? |
| A language other than Arabic or English | What breaks first? |
| Mac or Linux | Which step fails? The scripts expect Microsoft Edge. |

## Change something

- **Small fix:** open a pull request and say what was wrong and how you saw it.
- **Bigger change:** open an [idea](https://github.com/anashemat-source/book-summary/issues/new?template=idea.yml) first, so that you do not work for nothing.
- **Try your change** before you send it: `claude --plugin-dir <your copy>` loads it for one session, and `claude plugin validate <your copy>` checks the files. There are no automatic tests yet.

The files here are built from the maintainer's own working copy. An accepted change is carried over there first and comes out with the next version, so it may take a little while. Your pull request stays linked to it.

## Two rules

- **No books in this repository.** No pages, scans or summaries of books under copyright, in files, issues or pictures. Use a book in the public domain when you want to show something.
- **Nothing private.** Your writing sample, your name in a path, your notes: leave them out.

Your changes are shared under the [MIT licence](LICENSE) of this project.
