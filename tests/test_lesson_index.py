import json
import tempfile
import unittest
from datetime import date
from pathlib import Path

from lesson_index import grammar_topics, lesson_data, lesson_json


class LessonIndexTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.assets = Path(tmp.name)

    def extract(self, day):
        source = Path(__file__).resolve().parents[1] / "lektionen" / f"German_Lesson_{day}.html"
        return lesson_data(source.read_text(encoding="utf-8"), date.fromisoformat(day),
                           self.assets, self.assets)

    def test_weekday(self):
        lesson = self.extract("2026-07-09")
        self.assertEqual(lesson["date"], "2026-07-09")
        self.assertEqual(lesson["format"], "tag")
        self.assertEqual(lesson["title"], "Künstliche Intelligenz erobert den deutschen Arbeitsalltag")
        self.assertEqual(len(lesson["words"]), 10)
        self.assertIn("verzichten (auf)", lesson["words"])
        self.assertEqual(lesson["grammar"], [
            "Passiv in Berichten", 'Verallgemeinerung mit "Wer..."'])
        self.assertFalse(lesson["hasExercise"])
        self.assertFalse(lesson["hasAudio"])

    def test_weekend(self):
        (self.assets / "uebung_2026-09-19.json").touch()
        (self.assets / "2026-09-19-2.mp3").touch()
        lesson = self.extract("2026-09-19")
        self.assertEqual(lesson["format"], "wochenende")
        self.assertEqual(lesson["title"], "Teurer Tank, volle Körbe, neue Tabellenspitze")
        self.assertEqual(len(lesson["words"]), 13)
        self.assertNotIn("Wirtschaft", lesson["words"])
        self.assertIn("die Nachfrage", lesson["words"])
        self.assertEqual(lesson["words"][-1], "der Rekordmeister")
        self.assertEqual(lesson["grammar"], [
            "„um“ oder „auf“ — der wichtigste Unterschied bei Prozentzahlen",
            "Regeln ausdrücken: „nicht dürfen“ ist nicht „nicht müssen“"])
        self.assertTrue(lesson["hasExercise"])
        self.assertTrue(lesson["hasAudio"])

    def test_inline_json(self):
        records = [{"title": "A < B </script>"}]
        encoded = lesson_json(records)
        self.assertNotIn("<", encoded)
        self.assertEqual(json.loads(encoded), records)


class GrammarTopicTests(unittest.TestCase):
    def test_topics(self):
        self.assertEqual(grammar_topics(["Passiv mit Modalverb"]), ["Passiv", "Modalverben"])
        self.assertEqual(grammar_topics(["Konjunktiv I in der indirekten Rede"]),
                         ["Indirekte Rede und Konjunktiv I"])
        self.assertEqual(grammar_topics(["Konjunktiv II für Vermutungen"]), ["Konjunktiv II"])

    def test_no_false_matches(self):
        # "Präposition" is not word order, "Plusquamperfekt" not a number.
        self.assertNotIn("Wortstellung", grammar_topics(["Verben mit fester Präposition"]))
        self.assertEqual(grammar_topics(["Plusquamperfekt"]), ["Zeitformen"])

    def test_every_lesson_has_a_topic(self):
        root = Path(__file__).resolve().parents[1]
        for source in sorted((root / "lektionen").glob("German_Lesson_*.html")):
            day = date.fromisoformat(source.stem.replace("German_Lesson_", ""))
            lesson = lesson_data(source.read_text(encoding="utf-8"), day, root, root)
            self.assertTrue(lesson["topics"], source.name)
            self.assertEqual(len(lesson["headingTopics"]), len(lesson["grammar"]))
