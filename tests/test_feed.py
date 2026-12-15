import copy
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

import build_feed as feed
from lesen_woerter import WORD, resolve


class FeedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base_tmp = tempfile.TemporaryDirectory()
        cls.base = Path(cls.base_tmp.name)
        shutil.copytree(feed.ROOT / 'lesen', cls.base / 'lesen')
        shutil.copy2(feed.ROOT / 'lesen_woerterbuch.json', cls.base)
        shutil.copy2(feed.ROOT / 'lesen_ids.json', cls.base)
        (cls.base / 'audio').mkdir()
        cls.originals = {json.loads(p.read_text())['id']: json.loads(p.read_text())
                         for p in (cls.base / 'lesen').glob('*.json')}

    @classmethod
    def tearDownClass(cls):
        cls.base_tmp.cleanup()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        shutil.copytree(self.base, self.root, dirs_exist_ok=True)
        self.out = self.root / 'out'

    def write(self, name, value):
        (self.root / name).write_text(json.dumps(value, ensure_ascii=False))

    def load(self, name):
        return json.loads((self.root / name).read_text())

    def build(self, **kw):
        return feed.build(root=self.root, out=self.out, **kw)

    def topic(self, tid):
        return self.load(f'out/v1/topics/{tid}.json')

    def versions(self):
        return {r['id']: r['v'] for r in self.load('out/v1/index.json')['topics']}

    def test_roundtrip_and_shared_tokens_all_505_texts(self):
        self.build()
        count = 0
        dictionary = self.load('lesen_woerterbuch.json')
        for tid, source in self.originals.items():
            target = self.topic(tid)
            for level in feed.LEVELS:
                count += 1
                for raw, segments in zip(source['texte'][level]['absaetze'], target['levels'][level]['absaetze']):
                    self.assertEqual(raw.replace('*', ''), feed.join_segments(segments))
                    self.assertEqual(WORD.findall(raw.replace('*', '')),
                                     [s['t'] for s in segments if isinstance(s, dict)])
                    for seg in segments:
                        if isinstance(seg, dict):
                            self.assertEqual(resolve(seg['t'], dictionary),
                                             target['dict'][seg['d']])
            # Include titles, questions and options in round-trip verification.
            for level, loc, segments in feed.segment_lists(target):
                text = source['texte'][level]
                if loc == 'title':
                    raw = text['titel']
                elif isinstance(loc, int):
                    raw = text['absaetze'][loc]
                else:
                    parts = loc.split()
                    q = text['fragen'][int(parts[1])]
                    raw = q['q'] if len(parts) == 2 else q['o'][int(parts[3])]
                self.assertEqual(raw.replace('*', ''), feed.join_segments(segments))
        self.assertEqual(5 * len(self.originals), count)

    def test_topic_files_are_deterministic(self):
        self.build()
        first = {p.name: p.read_bytes() for p in (self.out / 'v1/topics').glob('*.json')}
        self.build()
        self.assertEqual(first, {p.name: p.read_bytes() for p in (self.out / 'v1/topics').glob('*.json')})

    def test_dictionary_change_versions_only_consumers(self):
        self.build()
        before = self.versions()
        form = 'Mina'
        consumers = {tid for tid in before if form in self.topic(tid)['dict']}
        self.assertTrue(consumers)
        self.assertLess(len(consumers), len(before))
        dictionary = self.load('lesen_woerterbuch.json')
        dictionary[form]['en'] += ' (updated)'
        self.write('lesen_woerterbuch.json', dictionary)
        self.build()
        after = self.versions()
        self.assertEqual(consumers, {tid for tid in before if before[tid] != after[tid]})

    def test_live_id_missing_source_fails_before_writes(self):
        (self.root / 'lesen/frei_anmeldung.json').unlink()
        with self.assertRaisesRegex(feed.FeedError, "live id 'anmeldung' has no source"):
            self.build()
        self.assertFalse(self.out.exists())

    def test_retired_id_returning_fails(self):
        registry = self.load('lesen_ids.json')
        registry['anmeldung'] = 'retired'
        self.write('lesen_ids.json', registry)
        with self.assertRaisesRegex(feed.FeedError, "retired id 'anmeldung' has returned"):
            self.build()
        self.assertFalse(self.out.exists())

    def test_new_ids_added_and_retired_ids_kept(self):
        registry = self.load('lesen_ids.json')
        del registry['anmeldung']
        registry['older-topic'] = 'retired'
        self.write('lesen_ids.json', registry)
        self.build(only=['anmeldung'])
        registry = self.load('lesen_ids.json')
        self.assertEqual('live', registry['anmeldung'])
        self.assertEqual('retired', registry['older-topic'])
        self.assertEqual(['anmeldung'], list(self.versions()))
        self.assertEqual(len(self.originals), sum(v == 'live' for v in registry.values()))

    def test_all_broken_source_errors_reported_before_writes(self):
        topic = self.load('lesen/frei_anmeldung.json')
        topic['bereich'] = 'unknown'
        text = topic['texte']['A1']
        text['absaetze'][-1] = text['absaetze'][-1].replace('*', '', 2)
        text['fragen'][0]['c'] = 3
        self.write('lesen/frei_anmeldung.json', topic)
        with self.assertRaises(feed.FeedError) as caught:
            self.build()
        message = str(caught.exception)
        for expected in ('unknown bereich', 'exactly 5 marked spans', 'c must be', 'frei_anmeldung.json', 'level=A1', 'paragraph=question 0'):
            self.assertIn(expected, message)
        self.assertFalse(self.out.exists())

    def test_invalid_json_and_wrong_field_types_report_errors(self):
        (self.root / 'lesen/broken.json').write_text('{')
        topic = self.load('lesen/frei_apotheke.json')
        topic['texte']['A2']['absaetze'] = 42
        topic['texte']['B1']['fragen'][0]['o'] = [{}, [], None]
        topic['texte']['B2']['fragen'][0]['c'] = True
        self.write('lesen/frei_apotheke.json', topic)
        with self.assertRaises(feed.FeedError) as caught:
            self.build()
        self.assertGreaterEqual(len(caught.exception.errors), 4)
        self.assertFalse(self.out.exists())

    def test_unresolved_paragraph_is_always_error(self):
        topic = self.load('lesen/frei_anmeldung.json')
        topic['texte']['A1']['absaetze'][0] += ' Zzzunresolvedword.'
        self.write('lesen/frei_anmeldung.json', topic)
        with self.assertRaisesRegex(feed.FeedError, 'paragraph=0.*Zzzunresolvedword'):
            self.build()

    def test_title_quiz_warnings_and_strict_errors(self):
        topic = self.load('lesen/frei_anmeldung.json')
        topic['texte']['A1']['titel'] = 'Zzztitel'
        topic['texte']['A1']['fragen'][0]['q'] = 'Zzzfrage?'
        self.write('lesen/frei_anmeldung.json', topic)
        result = self.build(only=['anmeldung'])
        self.assertTrue(any('Zzztitel' in warning for warning in result['warnings']))
        self.assertEqual(['Zzztitel'], self.topic('anmeldung')['levels']['A1']['titel'])
        with self.assertRaisesRegex(feed.FeedError, 'Zzzfrage'):
            self.build(strict=True)

    def test_multiword_keyword_and_exact_first_lookup(self):
        dictionary = {k: {'lemma': k, **{l: k for l in feed.LANGS}}
                      for k in ('Die', 'die', 'Schule', 'weiterführende')}
        used = {}
        segments = feed.tokenise('Die *weiterführende Schule*.', dictionary, used, 2)
        self.assertEqual('Die', segments[0]['d'])
        self.assertEqual([2, 2], [s['kw'] for s in segments if isinstance(s, dict) and 'kw' in s])
        self.assertEqual('Die weiterführende Schule.', feed.join_segments(segments))
        segments = feed.tokenise('Weiterführende', dictionary, {}, None)
        self.assertEqual('weiterführende', segments[0]['d'])

    def set_overlay(self, sentence='Mina meldet sich an.', records=None):
        topic = self.load('lesen/frei_anmeldung.json')
        topic['texte']['A1']['absaetze'][0] = sentence + ' ' + topic['texte']['A1']['absaetze'][0]
        self.write('lesen/frei_anmeldung.json', topic)
        record = {'p': 0, 's': 0, 'verb': 'meldet', 'particle': 'an', 'lemma': 'sich anmelden',
                  **{l: 'register' for l in feed.LANGS}}
        self.write('lesen_trennbar.json', {'anmeldung': {'A1': records or [record]}})
        return record

    def test_separable_overlay_links_both_parts_and_prunes_dict(self):
        self.set_overlay()
        self.build(only=['anmeldung'])
        topic = self.topic('anmeldung')
        linked = [s for s in topic['levels']['A1']['absaetze'][0] if isinstance(s, dict) and 'sep' in s]
        self.assertEqual(['meldet', 'an'], [s['t'] for s in linked])
        self.assertEqual([0, 0], [s['sep'] for s in linked])
        self.assertTrue(all(s['d'] == 'sep:sich anmelden' for s in linked))
        keys = {s['d'] for _, _, segs in feed.segment_lists(topic) for s in segs if isinstance(s, dict)}
        self.assertEqual(keys, set(topic['dict']))

    def test_overlay_occurrence_and_ambiguity(self):
        record = self.set_overlay('Mina meldet und meldet sich an.')
        with self.assertRaisesRegex(feed.FeedError, 'use verbIndex'):
            self.build()
        record['verbIndex'] = 1
        self.write('lesen_trennbar.json', {'anmeldung': {'A1': [record]}})
        self.build(only=['anmeldung'])
        segments = self.topic('anmeldung')['levels']['A1']['absaetze'][0]
        forms = [s for s in segments if isinstance(s, dict) and s['t'] == 'meldet']
        self.assertNotIn('sep', forms[0])
        self.assertIn('sep', forms[1])

    def sep_record(self, verb, particle, lemma, **extra):
        return {'p': 0, 's': 0, 'verb': verb, 'particle': particle,
                'lemma': lemma, **{l: lemma for l in feed.LANGS}, **extra}

    def linked_words(self):
        return [s for s in self.topic('anmeldung')['levels']['A1']['absaetze'][0]
                if isinstance(s, dict) and 'sep' in s]

    def test_particle_index_counts_prepositions_before_verb(self):
        record = self.sep_record('passt', 'auf', 'aufpassen')
        self.set_overlay('Auf dem Weg passt Mina auf Kinder auf.', [record])
        with self.assertRaisesRegex(feed.FeedError, 'use particleIndex'):
            self.build()
        record['particleIndex'] = 1  # lower-case preposition is occurrence 0
        self.write('lesen_trennbar.json', {'anmeldung': {'A1': [record]}})
        self.build(only=['anmeldung'])
        self.assertEqual(['passt', 'auf'], [s['t'] for s in self.linked_words()])
        segs = self.topic('anmeldung')['levels']['A1']['absaetze'][0]
        auf = [s for s in segs if isinstance(s, dict) and s['t'] == 'auf']
        self.assertNotIn('sep', auf[0])
        self.assertIn('sep', auf[1])
        # Whole sentence counting includes a preposition before the verb too.
        self.set_overlay('Auf dem Weg und auf Kinder passt Mina auf.', [dict(record, particleIndex=1)])
        self.build(only=['anmeldung'])
        self.assertEqual(['passt', 'auf'], [s['t'] for s in self.linked_words()][:2])

    def test_fronted_particle(self):
        self.set_overlay('Hinzu kommen neue Fragen.',
                         [self.sep_record('kommen', 'Hinzu', 'hinzukommen')])
        self.build(only=['anmeldung'])
        self.assertEqual(['Hinzu', 'kommen'], [s['t'] for s in self.linked_words()])
        self.assertEqual([0, 0], [s['sep'] for s in self.linked_words()])

    def test_shared_verb_owns_first_group_only(self):
        records = [self.sep_record('geht', 'hoch', 'hochgehen'),
                   self.sep_record('geht', 'runter', 'runtergehen', sharedVerb=True)]
        self.set_overlay('Der Preis geht hoch und runter.', records)
        self.build(only=['anmeldung'])
        words = self.linked_words()
        self.assertEqual(['geht', 'hoch', 'runter'], [s['t'] for s in words])
        self.assertEqual([0, 0, 1], [s['sep'] for s in words])
        self.assertEqual(['sep:hochgehen', 'sep:hochgehen', 'sep:runtergehen'],
                         [s['d'] for s in words])
        self.assertEqual([None, None, True], [s.get('sharedVerb') for s in words])
        # Reversing ownership requires reversing the explicit sharing flags.
        reversed_records = [dict(records[1], sharedVerb=False), dict(records[0], sharedVerb=True)]
        self.write('lesen_trennbar.json', {'anmeldung': {'A1': reversed_records}})
        self.build(only=['anmeldung'])
        self.assertEqual('sep:runtergehen', self.linked_words()[0]['d'])

    def test_shared_verb_rejects_orphan_overlap_and_duplicate_particle(self):
        first = self.sep_record('geht', 'hoch', 'hochgehen')
        second = self.sep_record('geht', 'runter', 'runtergehen')
        self.set_overlay('Der Preis geht hoch und runter.', [first, second])
        for records, error in [([first, second], 'overlaps'),
                               ([dict(second, sharedVerb=True)], 'earlier record'),
                               ([first, dict(first, sharedVerb=True)], 'overlaps')]:
            with self.subTest(error=error, records=records):
                self.write('lesen_trennbar.json', {'anmeldung': {'A1': records}})
                with self.assertRaisesRegex(feed.FeedError, error):
                    self.build()

    def test_particle_in_another_fragment_and_repeated_particle(self):
        record = self.sep_record('rief', 'an', 'anrufen', particleS=1, particleIndex=0)
        self.set_overlay('Mina rief Dr. Keller an, der an der Tür stand.', [record])
        self.build(only=['anmeldung'])
        self.assertEqual(['rief', 'an'], [s['t'] for s in self.linked_words()])
        for change in ({'particleS': 99}, {'particleS': True}, {'particleIndex': -1},
                       {'particleIndex': True}, {'particleIndex': 99}, {'particleP': 1}):
            with self.subTest(change=change):
                self.write('lesen_trennbar.json', {'anmeldung': {'A1': [dict(record, **change)]}})
                with self.assertRaises(feed.FeedError):
                    self.build()

    def test_checker_and_feed_agree_on_new_overlay_rules(self):
        import check_trennbar as checker
        cases = [('Hinzu kommen Fragen.', [self.sep_record('kommen', 'Hinzu', 'hinzukommen')]),
                 ('Mina rief Dr. Keller an.', [self.sep_record('rief', 'an', 'anrufen', particleS=1)]),
                 ('Der Preis geht hoch und runter.', [self.sep_record('geht', 'hoch', 'hochgehen'),
                  self.sep_record('geht', 'runter', 'runtergehen', sharedVerb=True)])]
        for sentence, records in cases:
            self.set_overlay(sentence, records)
            overlay = self.load('lesen_trennbar.json')
            errors, _ = checker.validate(overlay, {'anmeldung': self.load('lesen/frei_anmeldung.json')})
            self.assertEqual([], errors)
            self.build(only=['anmeldung'])

    def test_output_rejects_unmarked_singleton_and_marked_normal_pair(self):
        self.set_overlay()
        self.build(only=['anmeldung'])
        original = self.topic('anmeldung')
        sources, _, registry, _ = feed.validate_sources(self.root)
        for singleton in (True, False, "forged"):
            topic = copy.deepcopy(original)
            words = [s for s in topic['levels']['A1']['absaetze'][0]
                     if isinstance(s, dict) and 'sep' in s]
            if singleton:
                del words[1]['sep']
                if singleton == 'forged':
                    words[0]['sharedVerb'] = True
            else:
                words[1]['sharedVerb'] = True
            self.write('out/v1/topics/anmeldung.json', topic)
            with self.assertRaisesRegex(feed.FeedError, 'sep annotation differs from source overlay'):
                feed.validate_output(self.out / 'v1', sources, registry, self.root, {'anmeldung'})

    def test_full_real_overlay_builds_deterministically(self):
        shutil.copy2(feed.ROOT / 'lesen_trennbar.json', self.root)
        self.build(strict=True)
        before = {p.name: p.read_bytes() for p in (self.out / 'v1/topics').glob('*.json')}
        self.build(strict=True)
        self.assertEqual(before, {p.name: p.read_bytes() for p in (self.out / 'v1/topics').glob('*.json')})
        overlay = self.load('lesen_trennbar.json')
        expected = sum(len(rs) for ls in overlay.values() for rs in ls.values())
        groups = 0
        for tid in self.originals:
            for _, loc, segments in feed.segment_lists(self.topic(tid)):
                if isinstance(loc, int):
                    groups += len({s['sep'] for s in segments if isinstance(s, dict) and 'sep' in s})
        self.assertEqual(expected, groups)

    def test_audio_metadata_and_missing_fingerprint(self):
        name = 'lesen-anmeldung-A1.mp3'
        (self.root / 'audio' / name).write_bytes(b'test-audio')
        with self.assertRaisesRegex(feed.FeedError, 'missing/invalid fingerprint'):
            self.build()
        self.assertFalse(self.out.exists())
        self.write('audio/manifest.json', {'files': {name: {'fingerprint': 'a' * 64}}})
        with self.assertRaisesRegex(feed.FeedError, 'missing/invalid bytes'):
            self.build()
        self.write('audio/manifest.json', {'files': {name: {'fingerprint': 'a' * 64, 'bytes': 11}}})
        with self.assertRaisesRegex(feed.FeedError, 'differs from manifest'):
            self.build()
        self.write('audio/manifest.json', {'files': {name: {'fingerprint': 'a' * 64, 'bytes': 10}}})
        self.build(only=['anmeldung'])
        row = self.load('out/v1/index.json')['topics'][0]
        self.assertEqual({'A1': {'file': name, 'bytes': 10, 'v': 'a' * 12}}, row['audio'])
        self.assertFalse((self.out / 'audio').exists())
        (self.root / 'audio' / name).unlink()  # published elsewhere: the manifest is enough
        self.build(only=['anmeldung'])
        self.assertEqual(10, self.load('out/v1/index.json')['topics'][0]['audio']['A1']['bytes'])

    def test_optional_timing_marks(self):
        name = 'lesen-anmeldung-A1.mp3'
        self.write('audio/manifest.json', {'files': {name: {'fingerprint': 'a' * 64, 'bytes': 10}}})
        count = sum(map(len, feed.units_by_paragraph(self.originals['anmeldung']['texte']['A1'])))
        starts = list(range(count))
        self.write('audio/timings.json', {name: {'fingerprint': 'a' * 64, 'starts': starts, 'estimated': 0}})
        result = self.build(only=['anmeldung'], strict=True)
        self.assertEqual(self.load('out/v1/index.json')['topics'][0]['audio']['A1']['marks'], starts)
        self.assertFalse(result['warnings'])
        self.write('audio/timings.json', {name: {'fingerprint': 'b' * 64, 'starts': starts}})
        self.build(only=['anmeldung'])
        self.assertNotIn('marks', self.load('out/v1/index.json')['topics'][0]['audio']['A1'])
        for bad in [starts[:-1], [0] * count, [1] + starts[1:], [0, float('nan')] + starts[2:]]:
            self.write('audio/timings.json', {name: {'fingerprint': 'a' * 64, 'starts': bad}})
            result = self.build(only=['anmeldung'], strict=True)
            self.assertTrue(any('dropping invalid marks' in w for w in result['warnings']))
            self.assertNotIn('marks', self.load('out/v1/index.json')['topics'][0]['audio']['A1'])

    def test_output_validator_detects_tampered_file(self):
        self.build(only=['anmeldung'])
        topic = self.topic('anmeldung')
        topic['levels']['A1']['absaetze'][0][0]['t'] = 'WRONG'
        self.write('out/v1/topics/anmeldung.json', topic)
        sources, _, registry, _ = feed.validate_sources(self.root)
        with self.assertRaises(feed.FeedError) as caught:
            feed.validate_output(self.out / 'v1', sources, registry, self.root, {'anmeldung'})
        self.assertIn('hash mismatch', str(caught.exception))
        self.assertIn('round-trip mismatch', str(caught.exception))

    def test_failed_output_validation_does_not_replace_published_files(self):
        self.build(only=['anmeldung'])
        before = (self.out / 'v1/index.json').read_bytes()
        with patch.object(feed, 'validate_output', side_effect=feed.FeedError(['deliberate validation failure'])):
            with self.assertRaises(feed.FeedError):
                self.build(only=['apotheke'])
        self.assertEqual(before, (self.out / 'v1/index.json').read_bytes())


class ImageTests(unittest.TestCase):
    GOOD = {'url': 'https://images.unsplash.com/photo-1?ixid=x&ixlib=rb-4.1.0', 'color': '#a1b2c3', 'alt': 'A train',
            'author': 'Ana B', 'author_link': 'https://unsplash.com/@ana?utm_source=lexicon_atlas&utm_medium=referral',
            'photo_link': 'https://unsplash.com/photos/x?utm_source=lexicon_atlas&utm_medium=referral', 'id': 'x'}

    def test_valid_record_maps_to_camel_case(self):
        warnings = []
        image = feed.image_metadata(self.GOOD, 'bahn', warnings)
        self.assertEqual(image, {'url': self.GOOD['url'], 'color': '#a1b2c3', 'alt': 'A train', 'author': 'Ana B',
                                 'authorLink': self.GOOD['author_link'], 'photoLink': self.GOOD['photo_link']})
        self.assertEqual(warnings, [])

    def test_missing_record_is_silent(self):
        warnings = []
        self.assertIsNone(feed.image_metadata(None, 'bahn', warnings))
        self.assertEqual(warnings, [])

    def test_invalid_records_are_dropped_with_warning(self):
        for key, value in [('url', 'https://evil.example/p.jpg'), ('url', 'http://images.unsplash.com/p'),
                           ('author_link', 'javascript:alert(1)'), ('color', 'red'), ('author', ' ')]:
            warnings = []
            self.assertIsNone(feed.image_metadata({**self.GOOD, key: value}, 'bahn', warnings), key)
            self.assertEqual(len(warnings), 1)


if __name__ == '__main__':
    unittest.main()
