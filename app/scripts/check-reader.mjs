import { readFileSync, readdirSync } from 'node:fs';
import assert from 'node:assert/strict';
import { selectWord, isSelected, join, parsePreferences, sentenceFor, savedWord, filterTopics, markRead, markOpened, isRead, isNew, answer, resetAnswers, isDone, answersFor, review, dueWords, addDays, localDay, saveSelection, removeSavedWord, translationStyle, remainingQueue, endVisible, readingClock, validDay } from '../src/reader/model.ts';
const root = new URL('../', import.meta.url);
const files = readdirSync(new URL('feed-sample/v1/topics/', root));
let words = 0, resolved = 0, paragraphs = 0, groups = 0, marked = 0;
const unresolved = new Set();
const sources = { anmeldung: 'frei_anmeldung.json', apotheke: 'frei_apotheke.json', bahn: '2026-11-09_bahn.json' };
const wordPattern = /\p{L}+(?:-\p{L}+)*/gu;
for (const file of files) {
  const topic = JSON.parse(readFileSync(new URL(`feed-sample/v1/topics/${file}`, root)));
  const original = JSON.parse(readFileSync(new URL(`../lesen/${sources[topic.id]}`, root)));
  for (const [level, reading] of Object.entries(topic.levels)) {
    for (const [p, segments] of reading.absaetze.entries()) {
      paragraphs++;
      assert.equal(join(segments), original.texte[level].absaetze[p].replaceAll('*', ''), 'source round-trip');
      const tokens = [...join(segments).matchAll(wordPattern)].map(m => m[0]);
      words += tokens.length;
      assert.deepEqual(segments.filter(s => typeof s !== 'string').map(s => s.t), tokens, `${topic.id} ${level}: tokens match feed`);
      const seen = new Set();
      for (const [i, segment] of segments.entries()) {
        if (typeof segment === 'string') {
          for (const match of segment.matchAll(wordPattern)) unresolved.add(match[0]);
          continue;
        }
        const selection = selectWord(topic, level, p, i);
        assert.ok(selection, `${topic.id} ${level}: ${segment.t}`);
        resolved++;
        assert.ok(isSelected(selection, p, i, segment));
        assert.ok(!isSelected(selection, p + 1, i, segment), 'groups do not cross paragraphs');
        if (segment.sep !== undefined) {
          if (!seen.has(segment.sep)) { groups++; seen.add(segment.sep); }
          assert.equal(selection.entry.lemma, topic.dict[segment.d].lemma);
          const partners = segments.filter(s => typeof s !== 'string' && s.sep === segment.sep);
          assert.ok(partners.length === 2 || (partners.length === 1 && segment.sharedVerb));
          partners.forEach(partner => assert.ok(isSelected(selection, p, segments.indexOf(partner), partner)));
        } else if (segment.kw !== undefined) {
          marked++;
          assert.equal(selection.entry.lemma, reading.woerter[segment.kw].de);
          assert.equal(selection.entry.tr, reading.woerter[segment.kw].tr);
        }
      }
    }
  }
}
assert.deepEqual(parsePreferences(null), { level: 'A1', language: 'tr', saved: [], textSize: 'medium', followedAreas: [], progress: {}, opened: [], points: 0, streak: { count: 0, last: '' } });
assert.deepEqual(parsePreferences('{"level":"bad","language":"de","saved":["gehen","gehen",4]}'), { level: 'A1', language: 'tr', saved: [{ lemma: 'gehen', translations: null, sentence: '' }], textSize: 'medium', followedAreas: [], progress: {}, opened: [], points: 0, streak: { count: 0, last: '' } });
assert.equal(parsePreferences('{"level":"C1","language":"ar","saved":[]}').level, 'C1');
assert.throws(() => parsePreferences('{'));
assert.equal(resolved, words);
console.log(`${files.length} topics, ${paragraphs} paragraphs: ${resolved}/${words} words resolved (100%).`);
console.log(`${groups} separable groups and ${marked} marked tokens checked. Preference parsing passed.`);
console.log(`Unresolved: ${[...unresolved].join(', ') || 'none'}`);

// Regression: a separable group numbered zero must override a marked translation.
const fake = { dict: { 'sep:anrufen': { lemma: 'anrufen', tr: 'telefon etmek' } }, levels: { A1: {
  absaetze: [[{t:'rief', d:'sep:anrufen', sep:0, kw:0}, ' ', {t:'an', d:'sep:anrufen', sep:0}]],
  woerter: [{de:'rufen', tr:'çağırmak'}]
} } };
const combined = selectWord(fake, 'A1', 0, 0);
assert.equal(combined.entry.lemma, 'anrufen');
assert.equal(combined.form, 'rief … an');
assert.equal(selectWord(fake, 'A1', 0, 1), null);
assert.equal(selectWord(fake, 'A1', 0, 2).entry.lemma, 'anrufen');
console.log('Source round-trips and combined-verb precedence passed.');

// Same fragment boundaries as FEED.md, with the union of fragments for sep pairs.
const w = (t, sep) => ({t, d:t, ...(sep === undefined ? {} : {sep})});
assert.equal(sentenceFor(['Vorher. ', w('Mina'), ' liest. Danach.'], 1), 'Mina liest.');
const doctor = ['Vorher. Sie ', w('ruft',0), ' Dr. Klein ', w('an',0), '. Danach.'];
assert.equal(sentenceFor(doctor, 1), 'Sie ruft Dr. Klein an.');
assert.equal(sentenceFor(doctor, 3), 'Sie ruft Dr. Klein an.');
const date = ['Vorher. Er ', w('reist',0), ' am 10. Dezember ', w('ab',0), '. Danach.'];
assert.equal(sentenceFor(date, 1), 'Er reist am 10. Dezember ab.');
assert.equal(sentenceFor(date, 3), 'Er reist am 10. Dezember ab.');
assert.equal(sentenceFor(['Dr. ', w('Klein'), ' wartet.'], 1), 'Klein wartet.', 'literal feed rule does not guess abbreviations');
assert.equal(sentenceFor([w('Hinzu',0), ' ', w('kommen',0), ' Kosten. Schluss.'], 0), 'Hinzu kommen Kosten.');
assert.equal(sentenceFor([w('Titel')], 0), 'Titel');
assert.equal(sentenceFor(['Hallo! ', w('Weiter'), '? Ende.'], 1), 'Weiter?');
const entry = { lemma:'anrufen', en:'call', tr:'aramak', sq:'telefonoj', uk:'телефонувати', ar:'يتصل', fa:'تماس گرفتن' };
const record = savedWord({ entry, sentence:'Sie ruft Dr. Klein an.' });
const restored = parsePreferences(JSON.stringify({ level:'B2', language:'fa', saved:[record], textSize:'large', followedAreas:['Unterwegs','Unterwegs'] }));
assert.deepEqual(restored.saved, [record]);
assert.equal(restored.textSize, 'large');
assert.deepEqual(restored.followedAreas, ['Unterwegs']);
assert.deepEqual(parsePreferences('{"saved":["anrufen"]}', [{ dict:{a:entry} }]).saved, [{lemma:'anrufen',translations:record.translations,sentence:''}]);
assert.equal(parsePreferences('{"saved":[{"lemma":"x","translations":{"tr":1}}]}').saved[0].translations, null);
assert.equal(parsePreferences('{"textSize":"huge"}').textSize, 'medium');
const sampleTopics = [{bereich:'Unterwegs'}, {bereich:'Wohnen'}];
assert.deepEqual(filterTopics(sampleTopics,null,[]), sampleTopics);
assert.deepEqual(filterTopics(sampleTopics,null,['Unterwegs']), [sampleTopics[0]]);
assert.deepEqual(filterTopics(sampleTopics,'Wohnen',['Unterwegs']), [sampleTopics[1]]);
assert.deepEqual(filterTopics(sampleTopics,'Sport',[]), []);
console.log('Sentence boundaries, saved-word migration/round-trip and area filters passed.');

// Progress and "Neu" (step 3).
{
  let p = parsePreferences(null);
  p = markRead(p, 'bahn', 'A2', new Date('2026-12-13T10:00:00Z'));
  assert.ok(isRead(p, 'bahn', 'A2') && !isRead(p, 'bahn', 'B1'), 'read marks are per level');
  assert.equal(markRead(p, 'bahn', 'A2', new Date('2026-12-13T10:00:00.000Z')), p, 'marking twice changes nothing');
  p = markOpened(markOpened(p, 'bahn'), 'bahn');
  assert.deepEqual(p.opened, ['bahn']);
  const back = parsePreferences(JSON.stringify(p));
  assert.deepEqual(back.progress, { 'bahn:A2': { read: true, answers: [null, null, null], updated: '2026-12-13T10:00:00.000Z' } });
  assert.deepEqual(parsePreferences('{"progress":{"bad key":{"read":true},"x:A1":{"read":true,"answers":[1,"a"]}}}').progress,
    { 'x:A1': { read: true, answers: [1, null, null], updated: '' } }, 'bad progress entries are dropped or repaired');
  const today = new Date(2026, 11, 13, 9);
  assert.ok(isNew('2026-12-13', 'a', [], today) && isNew('2026-12-07', 'a', [], today), 'today and six days ago are new');
  assert.ok(!isNew('2026-12-06', 'a', [], today) && !isNew('2026-12-14', 'a', [], today), 'older or future dates are not');
  assert.ok(!isNew('2026-12-12', 'a', ['a'], today) && !isNew(null, 'a', [], today), 'opened or undated topics are not');
  console.log('Progress and new-topic rules passed.');
}

// Questions (step 6): one try each, done when all right, done survives a retry.
{
  const qs = [0, 2, 1].map(c => ({ c, q: ['?'], o: [['a'], ['b'], ['c']] }));
  let p = parsePreferences(null);
  p = answer(p, 't', 'B1', 0, 0, qs);
  assert.equal(answer(p, 't', 'B1', 0, 1, qs), p, 'an answered question is locked');
  p = answer(p, 't', 'B1', 1, 1, qs);
  p = answer(p, 't', 'B1', 2, 1, qs);
  assert.deepEqual(answersFor(p, 't', 'B1'), [0, 1, 1]);
  assert.ok(!isDone(p, 't', 'B1'), 'one wrong answer: not done');
  p = resetAnswers(p, 't', 'B1');
  assert.deepEqual(answersFor(p, 't', 'B1'), [null, null, null]);
  for (const [i, q] of qs.entries()) p = answer(p, 't', 'B1', i, q.c, qs);
  assert.ok(isDone(p, 't', 'B1') && !isRead(p, 't', 'B1'), 'quiz completion does not bypass the reading gate');
  p = resetAnswers(p, 't', 'B1');
  assert.ok(isDone(p, 't', 'B1'), 'done survives a retry');
  assert.ok(parsePreferences(JSON.stringify(p)).progress['t:B1'].done, 'done is stored');
  assert.ok(isRead(markRead(p, 't', 'B1'), 't', 'B1') && isDone(markRead(p, 't', 'B2'), 't', 'B1'));
  console.log('Question rules passed.');
}

// Every word in every question resolves when tapped (place "q<i>").
{
  let n = 0;
  for (const file of readdirSync(new URL('feed-sample/v1/topics/', root))) {
    const topic = JSON.parse(readFileSync(new URL(`feed-sample/v1/topics/${file}`, root)));
    for (const [level, reading] of Object.entries(topic.levels)) {
      assert.equal(reading.fragen.length, 3, `${topic.id} ${level}: three questions`);
      for (const [qi, q] of reading.fragen.entries()) {
        assert.ok(q.o.length === 3 && q.c >= 0 && q.c < 3, `${topic.id} ${level} q${qi}: options`);
        for (const [i, s] of q.q.entries()) if (typeof s !== 'string') { assert.ok(selectWord(topic, level, `q${qi}`, i), `${topic.id} ${level} q${qi}: ${s.t}`); n++; }
      }
    }
  }
  console.log(`Question words: ${n} resolved.`);
}

// Flashcards (step 7): spaced repeats.
{
  const t = '2026-12-13';
  assert.equal(addDays('2026-12-30', 3), '2027-01-02');
  assert.equal(localDay(new Date(2026, 0, 5)), '2026-01-05');
  let w = { lemma: 'gehen', translations: null, sentence: '' };
  assert.deepEqual(dueWords([w], t), [w], 'a new word is due');
  w = review(w, true, t); assert.deepEqual([w.box, w.due], [1, '2026-12-14']);
  w = review(w, true, '2026-12-14'); assert.deepEqual([w.box, w.due], [2, '2026-12-17']);
  assert.deepEqual(dueWords([w], '2026-12-16'), [], 'not due before its day');
  assert.equal(dueWords([w], '2026-12-17').length, 1);
  w = review(w, false, '2026-12-17'); assert.deepEqual([w.box, w.due], [0, '2026-12-17'], 'missed: starts over today');
  for (let i = 0; i < 8; i++) w = review(w, true, t);
  assert.deepEqual([w.box, w.due], [5, addDays(t, 30)], 'top box repeats every 30 days');
  const back = parsePreferences(JSON.stringify({ saved: [w, { lemma: 'x', box: 99, due: 'soon' }] })).saved;
  assert.deepEqual([back[0].box, back[0].due, back[1].box, back[1].due], [5, addDays(t, 30), undefined, undefined], 'schedule stored; bad values dropped');
  console.log('Flashcard rules passed.');
}

// Task 6: saved-word enrichment/removal preserves unrelated learner data.
{
  const translations = { en: 'go', tr: 'gitmek', sq: 'shkoj', uk: 'йти', ar: 'يذهب', fa: 'رفتن' };
  const selection = { entry: { lemma: 'gehen', ...translations }, sentence: 'Wir gehen nach Hause.' };
  const p = { ...parsePreferences(null), saved: [{ lemma: 'gehen', translations: null, sentence: '', box: 4, due: '2026-12-20' },
    { lemma: 'bleiben', translations, sentence: 'Wir bleiben.', box: 1, due: '2026-12-14' }], progress: { 'bahn:A1': { read: true, answers: [1, null, null], updated: 'test' } } };
  const enriched = saveSelection(p, selection);
  assert.equal(enriched.saved[0].box, 4);
  assert.equal(enriched.saved[0].due, '2026-12-20');
  assert.equal(enriched.saved[0].sentence, selection.sentence);
  assert.equal(saveSelection(enriched, selection), enriched, 'repeat save is harmless');
  const removed = removeSavedWord(enriched, 'gehen');
  assert.deepEqual(removed.saved, [p.saved[1]], 'removal drops the schedule with the word');
  assert.equal(removed.progress, p.progress, 'removal does not touch progress');
  assert.deepEqual(remainingQueue(['gehen', 'bleiben'], removed.saved), ['bleiben'], 'removed head does not finish other cards');
  assert.throws(() => parsePreferences('{"saved":{}}'));
  assert.throws(() => parsePreferences('{"progress":[]}'));
  assert.equal(validDay('2026-02-30'), false);
  assert.equal(validDay('2028-02-29'), true);
  const corrupted = parsePreferences(JSON.stringify({ saved: [{ ...enriched.saved[0], due: '2026-02-30' }], progress: { 'x:A1': { answers: [3, -1, 2] } } }));
  assert.equal(corrupted.saved[0].due, undefined);
  assert.deepEqual(corrupted.progress['x:A1'].answers, [null, null, 2]);
  for (const language of ['ar', 'fa']) assert.deepEqual(translationStyle(language), { writingDirection: 'rtl', textAlign: 'right' });
  assert.deepEqual(translationStyle('tr'), { writingDirection: 'ltr', textAlign: 'left' });
}
// Reading clock pauses while backgrounded/blurred; text end must be in view.
{
  assert.equal(endVisible(100, 500, 100, 500), true);
  assert.equal(endVisible(100, 500, 100, 501), false, 'player covers the end');
  assert.equal(endVisible(501, 500, 0, 500), false, 'already scrolled beyond the text');
  assert.equal(endVisible(0, 500, 0, Infinity), false, 'unmeasured level cannot be read');
  let clock = readingClock({ elapsed: 0, since: null }, true, 0);
  clock = readingClock(clock, false, 4000);
  clock = readingClock(clock, true, 60000);
  assert.equal(clock.elapsed, 4000, 'background time does not count');
  clock = readingClock(clock, true, 66000);
  assert.equal(clock.elapsed, 10000);
}
console.log('Task 6 learner-data, RTL and reading-clock regressions passed.');

const { hasQuestionsStarted } = await import('../src/reader/model.ts');
{
 const p = parsePreferences(null);
 assert.equal(hasQuestionsStarted(p, 'x', 'A1'), false);
 const returning = { ...p, progress: { 'x:A1': { read: true, answers: [null, 0, null], updated: '' }, 'x:B1': { read: true, answers: [null,null,null], done: true, updated: '' } } };
 assert.equal(hasQuestionsStarted(returning, 'x', 'A1'), true);
 assert.equal(hasQuestionsStarted(returning, 'x', 'B1'), true);
 assert.equal(hasQuestionsStarted(returning, 'x', 'A2'), false);
}
console.log('Task 7 A: question reveal rules passed.');

const { awardFlashcard, touchStreak, displayedStreak } = await import('../src/reader/model.ts');
{
 const qs = [0,1,2].map(c => ({ c, q:['?'], o:[['a'],['b'],['c']] }));
 let p = parsePreferences(null);
 const date = new Date(2026,11,31,12);
 p = answer(p,'rewards','A1',0,0,qs,date);
 assert.equal(p.points,10);
 assert.equal(answer(p,'rewards','A1',0,0,qs,date).points,10);
 p = answer(p,'rewards','A1',1,0,qs,date);
 assert.equal(p.points,10);
 p = resetAnswers(p,'rewards','A1');
 for (let i=0;i<3;i++) p=answer(p,'rewards','A1',i,i,qs,date);
 assert.equal(p.points,50,'three unique correct answers and one bonus');
 p=resetAnswers(p,'rewards','A1');
 for (let i=0;i<3;i++) p=answer(p,'rewards','A1',i,i,qs,date);
 assert.equal(p.points,50,'retry cannot repeat any reward');
 assert.equal(parsePreferences(JSON.stringify(p)).points,50);
 assert.deepEqual(parsePreferences(JSON.stringify(p)).progress,p.progress);
 let old=parsePreferences(JSON.stringify({progress:{'old:A1':{done:true,read:true,answers:[0,1,2],updated:''}}}));
 assert.equal(old.points,0,'migration never back-pays');
 old=resetAnswers(old,'old','A1');
 for(let i=0;i<3;i++) old=answer(old,'old','A1',i,i,qs,date);
 assert.equal(old.points,30,'old done flag cannot earn a completion bonus again');
 p={...p,saved:[{lemma:'gehen',translations:null,sentence:''}]};
 p=awardFlashcard(p,'gehen',true,'2026-12-31'); assert.equal(p.points,52);
 p=awardFlashcard(p,'gehen',false,'2026-12-31');
 p=awardFlashcard(p,'gehen',true,'2026-12-31'); assert.equal(p.points,52);
 p=awardFlashcard(p,'gehen',true,'2027-01-01'); assert.equal(p.points,54);
 assert.equal(p.streak.last,'2026-12-31','flashcards do not advance streak');
 p=touchStreak(p,'2026-12-31');assert.equal(p.streak.count,1);
 p=touchStreak(p,'2027-01-01');assert.equal(p.streak.count,2);
 assert.equal(displayedStreak(p,'2027-01-02'),2);
 assert.equal(displayedStreak(p,'2027-01-03'),0);
 p=touchStreak(p,'2027-01-03');assert.equal(p.streak.count,1);
 for(const points of [-1,1.2,'10',null,Number.MAX_SAFE_INTEGER+1]) assert.equal(parsePreferences(JSON.stringify({points})).points,0);
 const bad=parsePreferences(JSON.stringify({streak:{count:-2,last:'2026-02-30'},progress:{'x:A1':{earned:[true,1,false],bonus:1}},saved:[{lemma:'x',rewarded:'2026-02-30'}]}));
 assert.deepEqual(bad.streak,{count:0,last:''});assert.equal(bad.progress['x:A1'].earned,undefined);assert.equal(bad.progress['x:A1'].bonus,undefined);assert.equal(bad.saved[0].rewarded,undefined);
}
console.log('Task 7 B: reward caps, migration, streak calendar and validation passed.');

const { narrationUnits, unitPieces, currentNarrationUnit, textLineOffsets } = await import('../src/reader/model.ts');
{
 const reading = { titel: ['Titel: ein Test.'], absaetze: [[{t:'Dr',d:'Dr'}, '. ', {t:'Mina',d:'Mina'}, ' liest: Ja! Ende? Gut.'], ['Ein Satz.']] };
 const units = narrationUnits(reading);
 assert.deepEqual(units.map(u => join(unitPieces(u.place === -1 ? reading.titel : reading.absaetze[u.place], u.start, u.end).map(p=>p.segment))), ['Titel: ein Test.', 'Dr.', 'Mina liest:', 'Ja!', 'Ende?', 'Gut.', 'Ein Satz.']);
 for (const place of [-1,0,1]) {
   const segments = place === -1 ? reading.titel : reading.absaetze[place];
   const ranges = units.filter(u=>u.place===place);
   const pieces = ranges.flatMap((u,i)=>unitPieces(segments,u.start,ranges[i+1]?.start??u.end));
   assert.equal(join(pieces.map(p=>p.segment)),join(segments),'rendering preserves every space and punctuation');
   for(const p of pieces) if(typeof p.segment!=='string') assert.equal(p.segment,segments[p.index],'word taps retain original segment index');
 }
 const marks=[0,2,4,6,8,10,12];
 assert.equal(currentNarrationUnit(marks,units,5),2);
 assert.equal(currentNarrationUnit(marks,units,4),2);
 assert.equal(currentNarrationUnit(marks,units,1),0,'rewind updates selection');
 assert.equal(currentNarrationUnit(marks,units,100),6);
 assert.equal(currentNarrationUnit(undefined,units,1),-1);
 assert.equal(currentNarrationUnit([0],units,1),-1,'mismatched marks disable highlight');
 assert.deepEqual(textLineOffsets('Ein Satz.',[{text:'Ein ',y:0,height:20},{text:'Satz.',y:20,height:20}]).map(l=>[l.start,l.end]),[[0,4],[4,9]]);
 for (const file of files) {
   const topic=JSON.parse(readFileSync(new URL(`feed-sample/v1/topics/${file}`,root)));
   for(const reading of Object.values(topic.levels)) {
     const units=narrationUnits(reading);
     assert.equal(units.length,1+reading.absaetze.reduce((n,p)=>n+join(p).split(/(?<=[.!?:]) /).length,0));
   }
 }
}
console.log('Task 7 C: narration ranges, original word indices, seek and line mapping passed.');
