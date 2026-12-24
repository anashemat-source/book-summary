// For every book, on a PC or a phone: type in the worksheets, come back to where you stopped,
// and a contents button that shows when you scroll back up, so it does not cover the words you read.
// Nothing leaves the device. If the phone does not allow a file to remember things, the worksheet says so.
(() => {
  const ar = document.documentElement.lang === 'ar', key = 'book: ' + document.title;
  let mem = {}, keeps = true;
  const save = () => { try { localStorage.setItem(key, JSON.stringify(mem)); } catch { keeps = false; } };
  try { mem = JSON.parse(localStorage.getItem(key)) || {}; } catch { keeps = false; }
  save();

  const field = (e, id) => {
    try { e.contentEditable = 'plaintext-only'; } catch { e.contentEditable = 'true'; }
    e.setAttribute('role', 'textbox');
    e.setAttribute('aria-multiline', 'true');
    e.setAttribute('aria-label', ar ? 'اكتب هنا' : 'Write here');
    e.textContent = mem[id] || '';
    e.addEventListener('input', () => { mem[id] = e.innerText.trim() ? e.innerText : ''; save(); });
  };
  document.querySelectorAll('.sheet').forEach((sheet, i) => {
    sheet.querySelectorAll('.write, td').forEach((e, j) => {
      if (e.matches('td')) {
        if (e.textContent.trim()) return;
        e.append(Object.assign(document.createElement('div'), { className: 'fill' }));
        e = e.lastChild;
      }
      field(e, i + '.' + j);
    });
    sheet.append(Object.assign(document.createElement('p'), { className: 'kept', textContent: keeps
      ? (ar ? 'دوس على السطور واكتب. كلامك بيتحفظ على الجهاز ده بس.' : 'Tap the lines and write. Your words are kept on this device only.')
      : (ar ? 'الجهاز ده مش بيحفظ اللي بتكتبه هنا. انقله على الورق قبل ما تقفل.' : 'This device does not keep what you write here. Copy it to paper before you close the page.') }));
  });

  const heads = [...document.querySelectorAll('.ch h2, .ch .body h3')], link = document.getElementById('resume');
  const stop = heads[mem.at];
  if (link && stop) {
    stop.id = stop.id || 'stopped-here';
    link.href = '#' + stop.id;
    link.textContent = (ar ? 'كمّل من: ' : 'Continue from: ') + stop.firstChild.textContent.trim();
    link.hidden = false;
  }
  const totoc = document.querySelector('.totoc');
  let wait, was = 0;
  if (totoc) totoc.hidden = true;
  addEventListener('scroll', () => {
    if (totoc && Math.abs(scrollY - was) > 8) { totoc.hidden = scrollY > was || scrollY < innerHeight; was = scrollY; }
    clearTimeout(wait);
    wait = setTimeout(() => {
      const at = heads.filter(h => h.getBoundingClientRect().top < 120).length - 1;
      if (at >= 0) { mem.at = at; save(); }
    }, 400);
  }, { passive: true });
})();
