"""Source lesson fields shared by the archive and vocabulary patcher."""
from html import unescape
import json
import re


def german_word(cell_html):
    s = re.sub(r'<span class="rep">.*?</span>', '', cell_html, flags=re.S)
    # Cross-reference/repetition notes are display annotations, not part of
    # the dictionary headword. Keep useful forms such as plurals in <i> tags.
    s = re.sub(r'<i>\((?:Wiederholung|verwandt:).*?</i>', '', s, flags=re.S)
    return unescape(re.sub(r"<[^>]+>", "", s)).strip()


def plain_text(fragment):
    return " ".join(unescape(re.sub(r"<[^>]+>", "", fragment)).split())


# Grammar headings are free text ("„Mit einem Sieg …“ – Konjunktiv II ohne
# „wenn“"), so almost none repeats verbatim. The archive filter groups them
# into broad topics by keyword; a heading may belong to several topics or
# none (it stays findable through the search field).
GRAMMAR_TOPICS = [
    ("Indirekte Rede und Konjunktiv I", r"konjunktiv i\b(?!i)|indirekte[nr]? rede|redewiedergabe"),
    ("Konjunktiv II", r"konjunktiv ii|würde|irreal|hätte|wäre"),
    ("Passiv", r"passiv"),
    ("Modalverben", r"modalverb|\bsollen\b|\bsollte\b|\bdürfen\b|\bdürfte\b|\bmüssen\b|\bmuss nicht\b|\bdarf nicht\b|nicht brauchen"),
    ("Relativsätze", r"relativ|\bwer\b|wer-sätze|dessen|deren"),
    ("Partizipien", r"partizip"),
    ("Nebensätze und Konnektoren", r"nebensatz|nebensätze|konnektor|\bdass\b|dass-sätze|\bob\b|ob-sätze|indirekte frage|obwohl|\bweil\b|während|bevor|nachdem|sobald|solange|seitdem|falls|\bwenn\b|\bje\b|desto|sodass|\bdamit\b|trotzdem|deshalb|dennoch|zweiteilig|sowohl|weder|entweder|nicht nur|sondern|\bzwar\b|allerdings|dagegen|es sei denn|kausal|konzessiv|temporal|final|konsekutiv|adversativ|gegensatz"),
    ("Infinitiv mit zu", r"infinitiv|um … zu|um\.\.\. ?zu|statt … zu|ohne … zu"),
    ("Verben und Präpositionen", r"präposition|verb(en)? mit|da\(r\)|wo\(r\)"),
    ("Vergleiche", r"komparativ|superlativ|vergleich|so … wie|immer mehr"),
    ("Zahlen und Veränderungen", r"zahl|prozent|statistik|anteil|\bminus\b|\bplus\b|steigen|sinken|veränderung|unterschiede mit|„um“|„auf“|von … auf|grenzwert|ungefähr|rund“|knapp“"),
    ("Zeitangaben", r"zeitangabe|zeit richtig|frist|termin|„seit|„ab“|„bis“|schon“ und „erst|„erst“|vormittag"),
    ("Nomen und Nominalstil", r"nominal|\bnomen|-ung\b|substantiv|komposit"),
    ("Zeitformen", r"präteritum|perfekt|plusquamperfekt|futur|zeitform|tempus|präsens"),
    ("Reflexive Verben", r"reflexiv|\bsich\b"),
    ("Trennbare Verben", r"trennbar|präfix"),
    ("Kasus und Artikel", r"dativ|akkusativ|genitiv|kasus|artikel|n-deklination|adjektivendung|deklination"),
    ("Wortstellung", r"wortstellung|satzbau|\bposition|inversion|satzklammer|mittelfeld|nach vorne|„es war"),
]
_TOPIC_RES = [(name, re.compile(pattern)) for name, pattern in GRAMMAR_TOPICS]


def grammar_topics(headings):
    """Broad topics for a lesson's grammar headings, in GRAMMAR_TOPICS order."""
    text = [h.lower() for h in headings]
    return [name for name, rx in _TOPIC_RES if any(rx.search(h) for h in text)]


def lesson_data(source, day, exercise_dir, audio_dir):
    """Read only the lesson panels, excluding styles, examples and section labels."""
    def panel(name):
        match = re.search(rf'<section id="{name}"[^>]*>(.*?)</section>', source, re.S)
        if not match:
            raise ValueError(f"{day}: missing {name} panel")
        return match[1]

    reading = panel("lese")
    heading = re.search(r'<h2 class="heading">(.*?)</h2>', reading, re.S)
    words = [german_word(cell) for cell in re.findall(
        r'<tr\b[^>]*>\s*<td\b[^>]*>(.*?)</td>', panel("vokabular"), re.S)]
    grammar = [plain_text(label).rstrip(":").strip() for label in re.findall(
        r'<div class="grammar-block">\s*<p>\s*<b>(.*?)</b>', panel("grammatik"), re.S)]
    if not heading or not words or not grammar:
        raise ValueError(f"{day}: incomplete archive data")
    return {
        "date": day.isoformat(),
        "title": plain_text(heading[1]),
        "format": "wochenende" if 'class="art-kicker"' in reading else "tag",
        "words": words,
        "grammar": grammar,
        "topics": grammar_topics(grammar),
        "headingTopics": [grammar_topics([h]) for h in grammar],
        "hasExercise": (exercise_dir / f"uebung_{day}.json").is_file(),
        "hasAudio": any((audio_dir / f"{day}-{i}.mp3").is_file()
                        for i in range(reading.count('<div class="card">'))),
    }


def lesson_json(records):
    return json.dumps(records, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
