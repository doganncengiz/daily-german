#!/usr/bin/env python3
"""Coverage check for the reader's word dictionary.

Lists every word form in lesen/*.json that lesen_woerterbuch.json cannot
resolve, with the lowest level it occurs in and one example sentence.

    python3 lesen_woerter.py            # summary per level
    python3 lesen_woerter.py --tsv A2   # missing paragraph forms as TSV
    python3 lesen_woerter.py --all      # include titles, questions and options
    python3 lesen_woerter.py --tsv-all A2  # form, text level, example (all fields)

Lookup rule (the app must use the same one): exact form first, then the form
with a lower-case first letter (sentence-initial words).
"""
import argparse
import glob, json, os, re

ROOT = os.path.dirname(os.path.abspath(__file__))
LEVELS = ["A1", "A2", "B1", "B2", "C1"]
WORD = re.compile(r"[^\W\d_]+(?:-[^\W\d_]+)*")


def forms(all_fields=False):
    level, example = {}, {}
    for path in sorted(glob.glob(os.path.join(ROOT, "lesen", "*.json"))):
        with open(path, encoding="utf-8") as f:
            topic = json.load(f)
        for lv in LEVELS:
            text = topic["texte"][lv]
            fields = list(text["absaetze"])
            if all_fields:
                fields.append(text["titel"])
                for question in text["fragen"]:
                    fields.append(question["q"])
                    fields.extend(question["o"])
            for field_index, para in enumerate(fields):
                plain = para.replace("*", "")
                # Preserve the whole title/prompt/option as its example.
                sentences = (re.split(r"(?<=[.!?:]) ", plain)
                             if field_index < len(text["absaetze"]) else [plain])
                for sent in sentences:
                    for w in WORD.findall(sent):
                        if w not in level or LEVELS.index(lv) < LEVELS.index(level[w]):
                            level[w], example[w] = lv, sent
    return level, example


def resolve(word, wb):
    return wb.get(word) or wb.get(word[0].lower() + word[1:])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true", help="include titles and quiz text")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--tsv", choices=LEVELS, help="missing forms and examples (legacy two-column format)")
    group.add_argument("--tsv-all", choices=LEVELS, help="missing forms, text levels and examples from all fields")
    args = parser.parse_args()
    path = os.path.join(ROOT, "lesen_woerterbuch.json")
    wb = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    all_fields = args.all or args.tsv_all is not None
    level, example = forms(all_fields=all_fields)
    lower = {w for w in level}
    missing = {lv: [] for lv in LEVELS}
    for w in sorted(level, key=str.lower):
        if resolve(w, wb):
            continue
        low = w[0].lower() + w[1:]
        if w[0].isupper() and low in lower:
            continue  # reported under its lower-case form
        missing[level[w]].append(w)
    if args.tsv or args.tsv_all:
        for w in missing[args.tsv or args.tsv_all]:
            if args.tsv_all:
                print(f"{w}\t{level[w]}\t{example[w]}")
            else:
                print(f"{w}\t{example[w]}")
        return
    total = sum(len(v) for v in missing.values())
    scope = "all fields" if all_fields else "the texts"
    print(f"{len(wb)} entries; {len(level)} forms in {scope}; {total} unresolved")
    for lv in LEVELS:
        print(f"  first seen in {lv}: {len(missing[lv])} unresolved")


if __name__ == "__main__":
    main()
