// Inlined by build_site.py. Keep the original month list intact without JS.
(() => {
  const byId = id => document.getElementById(id);
  const lessons = JSON.parse(byId('lesson-data').textContent);
  const filters = byId('filters');
  const chips = filters.querySelectorAll('button');
  const query = byId('query');
  const grammar = byId('grammar');
  const results = byId('results');
  const count = byId('result-count');
  const reset = byId('reset');
  const key = 'dg-index-filter';

  // Broad grammar topics (lesson_index.GRAMMAR_TOPICS), with lesson counts.
  const frequencies = new Map();
  for (const lesson of lessons) {
    for (const topic of lesson.topics) frequencies.set(topic, (frequencies.get(topic) || 0) + 1);
  }
  const topics = [...frequencies.keys()].sort(new Intl.Collator('de').compare);
  for (const topic of topics) grammar.add(new Option(`${topic} (${frequencies.get(topic)})`, topic));

  // Lessons marked as read in the lesson pages (W4), stored in this browser only.
  const DATE = /^\d{4}-\d{2}-\d{2}$/;
  function doneDates() {
    try {
      const value = JSON.parse(localStorage.getItem('dg-done') || '[]');
      return new Set(Array.isArray(value) ? value.filter(d => typeof d === 'string' && DATE.test(d)) : []);
    } catch { return new Set(); }
  }
  let done = doneDates();

  let format = '';
  let exercise = false;
  let read = '';
  try {
    const saved = JSON.parse(localStorage.getItem(key));
    if (saved) {
      if (['tag', 'wochenende'].includes(saved.format)) format = saved.format;
      exercise = saved.exercise === true;
      if (['read', 'unread'].includes(saved.read)) read = saved.read;
      if (topics.includes(saved.grammar)) grammar.value = saved.grammar;
    }
  } catch {} // Filtering also works without storage.

  function fold(value) {
    return value.normalize('NFC').toLowerCase().replaceAll('ß', 'ss');
  }

  // Escape typed punctuation first. Match each umlaut independently so mixed
  // spellings like "Büropraesenz" work without changing "ue" in "neue".
  function searchPattern(term) {
    const escaped = fold(term).replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    const variants = {
      ae: '(?:ae|ä)', oe: '(?:oe|ö)', ue: '(?:ue|ü)',
      a: '[aä]', o: '[oö]', u: '[uü]'
    };
    return new RegExp(escaped.replace(/ae|oe|ue|[aou]/g, part => variants[part]));
  }

  const dates = new Intl.DateTimeFormat('de-DE', {
    day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC'
  });

  function resultRow(lesson, matches) {
    const row = document.createElement('li');
    const link = document.createElement('a');
    link.href = 'German_Lesson_' + lesson.date + '.html';
    const date = document.createElement('span');
    date.className = 'd';
    date.textContent = dates.format(new Date(lesson.date));
    const body = document.createElement('span');
    const title = document.createElement('span');
    title.className = 't';
    title.textContent = lesson.title;
    body.append(title);
    if (matches.size) {
      const detail = document.createElement('span');
      detail.className = 'match';
      detail.textContent = [...matches].join(' · ');
      body.append(detail);
    }
    link.append(date, body);
    row.append(link);
    return row;
  }

  function render() {
    const term = query.value.trim();
    const selected = grammar.value;
    const filtered = Boolean(format || exercise || selected || read);
    for (const chip of chips) {
      const id = chip.dataset.filter;
      const pressed = id === 'exercise' ? exercise
        : id === 'read' || id === 'unread' ? read === id
        : id ? format === id : !filtered;
      chip.setAttribute('aria-pressed', String(pressed));
    }
    const active = filtered || Boolean(term);
    byId('months').hidden = active;
    results.hidden = !active;
    reset.hidden = true;
    if (!active) {
      results.replaceChildren();
      count.textContent = '';
      count.className = '';
      markDone();
      return;
    }

    const rows = [];
    const pattern = searchPattern(term);
    for (const lesson of lessons) {
      if (format && lesson.format !== format) continue;
      if (exercise && !lesson.hasExercise) continue;
      if (selected && !lesson.topics.includes(selected)) continue;
      if (read === 'read' && !done.has(lesson.date)) continue;
      if (read === 'unread' && done.has(lesson.date)) continue;
      const matches = new Set();
      if (term) {
        for (const field of [...lesson.words, ...lesson.grammar]) {
          if (pattern.test(fold(field))) matches.add(field);
        }
        if (!matches.size && !pattern.test(fold(lesson.title))) continue;
      }
      if (selected) {
        lesson.grammar.forEach((heading, i) => {
          if ((lesson.headingTopics[i] || []).includes(selected)) matches.add(heading);
        });
      }
      rows.push(resultRow(lesson, matches));
    }
    results.replaceChildren(...rows);
    markDone();
    count.className = 'month';
    count.textContent = rows.length === 0 ? 'Keine Lektion gefunden'
      : rows.length === 1 ? '1 Lektion' : rows.length + ' Lektionen';
    reset.hidden = rows.length !== 0;
  }

  function updateFilters() {
    try {
      localStorage.setItem(key, JSON.stringify({format, exercise, read, grammar: grammar.value}));
    } catch {}
    render();
  }

  for (const chip of chips) {
    chip.addEventListener('click', () => {
      const id = chip.dataset.filter;
      if (!id) {
        format = '';
        exercise = false;
        read = '';
        grammar.value = '';
      } else if (id === 'exercise') {
        exercise = !exercise;
      } else if (id === 'read' || id === 'unread') {
        read = read === id ? '' : id;
      } else {
        format = format === id ? '' : id;
      }
      updateFilters();
    });
  }
  reset.addEventListener('click', () => {
    query.value = '';
    chips[0].click();
    query.focus();
  });
  query.addEventListener('input', render);
  grammar.addEventListener('change', updateFilters);

  // ✓ after every lesson link that is marked as read, plus the progress
  // line above the archive and the saved-words line in the review box.
  function markDone() {
    for (const link of document.querySelectorAll('a[href^="German_Lesson_"]')) {
      const date = link.getAttribute('href').slice(14, 24);
      const mark = link.querySelector('.done-mark');
      if (done.has(date) && !mark) {
        const span = document.createElement('span');
        span.className = 'done-mark';
        span.textContent = '✓';
        span.title = 'Gelesen';
        const hidden = document.createElement('span');
        hidden.className = 'sr-only';
        hidden.textContent = ' (gelesen)';
        span.append(hidden);
        (link.querySelector('.t, .lt') || link).append(span);
      } else if (!done.has(date) && mark) {
        mark.remove();
      }
    }
    const known = lessons.filter(l => done.has(l.date)).length;
    const line = byId('progress-line');
    line.hidden = known === 0;
    line.textContent = `${known} von ${lessons.length} Lektionen gelesen`;
  }

  function reviewInfo() {
    const info = byId('review-info');
    if (!info) return;
    let saved = [];
    try {
      const value = JSON.parse(localStorage.getItem('dg-saved') || '[]');
      if (Array.isArray(value)) saved = value.filter(w => w && typeof w.de === 'string');
    } catch {}
    if (!saved.length) return;
    const d = new Date();
    const today = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
    const due = saved.filter(w => typeof w.due !== 'string' || w.due <= today).length;
    info.textContent = `${saved.length} ${saved.length === 1 ? 'Wort' : 'Wörter'} gespeichert · ${due} heute fällig`;
  }

  window.addEventListener('storage', event => {
    if (event.key === 'dg-done' || event.key === null) { done = doneDates(); render(); }
    if (event.key === 'dg-saved' || event.key === null) reviewInfo();
  });
  window.addEventListener('pageshow', () => { done = doneDates(); render(); reviewInfo(); });
  render();
  reviewInfo();
  filters.hidden = false;
})();
