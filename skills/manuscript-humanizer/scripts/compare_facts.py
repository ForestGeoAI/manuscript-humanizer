# -*- coding: utf-8 -*-
"""Compare the numbers, units, citations, and figure and table callouts of a source text with those of its revision
or translation. For two English texts, also compare how often hedges, negations, words of
degree, association, and cause, and strong claim words occur.

It never edits a file. It lists differences for a person to check, and a listed difference is not always an error:
an edit may repeat a value, write "3" as "three", or move a clause on purpose.
An empty report does not prove that the meaning is unchanged.

Usage:
    python compare_facts.py <source> <revised>        (.md, .txt, or .docx; the source may be Korean)

The reference list (everything after a "References" heading) is skipped. Tables are included.
Exit status: 0 when nothing is listed, 1 when something is listed, 2 when a file cannot be read.
"""
import argparse
import collections
import os
import re
import sys
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_style import body_only, read_text  # noqa: E402

WORDS = {w: str(n) for n, w in enumerate(
    "one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen "
    "eighteen nineteen".split(), 1)}
WORDS.update({w: str(n * 10) for n, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split(), 2)})
MONTHS = ("January February March April May June July August September October November December").split()

# canonical unit -> spellings; matched case-sensitively, longest first
UNITS = {
    "percentage point": ["%p", "%P", "% p", "percentage points", "percentage point", "퍼센트포인트"],
    "%": ["%", "percent", "per cent", "퍼센트"],
    "°C": ["°C", "℃", "degrees Celsius"],
    "°": ["°", "degrees"],
    "km²": ["km²", "km2", "km^2", "㎢", "square kilometers", "square kilometres"],
    "m²": ["m²", "m2", "m^2", "㎡", "square meters", "square metres"],
    "cm²": ["cm²", "cm2", "cm^2", "square centimeters", "square centimetres"],
    "m³": ["m³", "m3", "m^3", "㎥", "cubic meters", "cubic metres"],
    "ha": ["ha", "hectares", "hectare", "헥타르"],
    "km": ["km", "㎞", "kilometers", "kilometres", "kilometer", "kilometre", "킬로미터"],
    "cm": ["cm", "㎝", "centimeters", "centimetres", "centimeter", "centimetre", "센티미터"],
    "mm": ["mm", "㎜", "millimeters", "millimetres", "millimeter", "millimetre", "밀리미터"],
    "µm": ["µm", "μm", "㎛", "micrometers", "micrometres"],
    "m": ["m", "meters", "metres", "meter", "metre", "미터"],
    "kg": ["kg", "㎏", "kilograms", "kilogram", "킬로그램"],
    "mg": ["mg", "㎎", "milligrams", "milligram"],
    "g": ["g", "grams", "gram", "그램"],
    "mL": ["mL", "ml", "milliliters", "millilitres"],
    "L": ["L", "liters", "litres", "liter", "litre", "리터"],
    "second": ["s", "sec", "seconds", "second", "초"],
    "minute": ["min", "mins", "minutes", "minute", "분"],
    "hour": ["h", "hr", "hrs", "hours", "hour", "시간"],
    "day": ["days", "day", "일간"],
    "week": ["weeks", "week", "주간"],
    "month": ["months", "month", "개월"],
    "year": ["years", "year", "yrs", "yr", "년간", "년"],
}
UNIT_OF = {spelling: unit for unit, spellings in UNITS.items() for spelling in spellings}
UNIT_RE = "|".join(re.escape(u) for u in sorted(UNIT_OF, key=len, reverse=True))
SCALES = {"천": 10**3, "만": 10**4, "억": 10**8, "thousand": 10**3, "million": 10**6, "billion": 10**9}

NUMBER = re.compile(
    r"(?P<comp>[<>≤≥=±]\s*)?"
    r"(?P<sign>(?<![\w)%.])[-\u2212\u2013](?=\.?\d))?"
    r"(?<![A-Za-z\d])(?P<num>\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?|\.\d+)"
    r"(?:\s?(?P<scale>천|만|억|thousand\b|million\b|billion\b))?"
    rf"(?:[\s-]?(?P<unit>{UNIT_RE})(?![A-Za-z\d²³]))?")
WORD_NUMBER = re.compile(r"\b(?:(?P<tens>twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)-)?(?P<word>"
                         + "|".join(sorted(WORDS, key=len, reverse=True))
                         + rf")\b(?:[\s-](?P<unit>{UNIT_RE})(?![A-Za-z\d²³]))?", re.I)
# superscripts and subscripts: 10⁻³ or 10^-3 is a power; ha⁻¹, SO₄²⁻, and δ¹⁵N are read as ha-1, SO42-, and δ15N
SCRIPT = "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻₀₁₂₃₄₅₆₇₈₉₊₋"
PLAIN = str.maketrans(SCRIPT + "\u2212\u2013", "0123456789+-0123456789+-" + "--")
POWER = re.compile(rf"(?<![\w.,])10(?:\^\{{?(?P<caret>[-+\u2212\u2013]?\d+)\}}?|(?P<script>[⁺⁻]?[⁰¹²³⁴⁵⁶⁷⁸⁹]+))"
                   rf"(?:\s?(?P<unit>{UNIT_RE})(?![A-Za-z\d²³]))?")
SCRIPTED = re.compile(rf"([A-Za-zµμ]+)([{SCRIPT}]+)")
ISOTOPE = re.compile(r"(?<![A-Za-z\d])(?:[δΔ∆]\s?[\d⁰¹²³⁴⁵⁶⁷⁸⁹]{1,3}|[⁰¹²³⁴⁵⁶⁷⁸⁹]{1,3})[A-Z][a-z]?(?![a-z])")

# callouts: "Fig. 2a", "Figs. 2–4", "Table S1", "Eq. (3)", "그림 2a", "표 1"
ITEM = r"\(?[A-Z]?\d+(?:\.\d+)?(?:\([a-h]\)|[a-hA-H](?![A-Za-z\d]))?\)?"
LIST_END = r"(?=\s?(?:[,;)\]&\u2013-]|and\b|\.(?:\s|$)|$))"
CALLOUT = re.compile(
    rf"(?:\b(?P<plural>Figures|Figs\.?|figs\.|Tables|Equations|Eqs\.?|eqs\.)|\b(?P<single>Figure|Fig\.?|fig\.|Table|Equation|Eq\.?|eq\.)"
    rf"|(?<![가-힣])(?P<korean>그림|표|식))\s?(?P<items>{ITEM}(?!\d|\s?개)"
    rf"(?:\s?[\u2013-]\s?(?:{ITEM}|[b-hB-H]\b)|(?:,\s?(?:and\s|&\s)?|\s(?:and|&)\s)[b-h]\b"
    rf"|(?(plural)(?:,?\s(?:and|&)\s{ITEM}|,\s?{ITEM}{LIST_END})|(?!)))*)")
CALLOUT_KIND = {"f": "Figure", "t": "Table", "e": "Equation", "그": "Figure", "표": "Table", "식": "Equation"}

IDENTIFIER = re.compile(r"(?<![A-Za-z\d])[A-Za-z]{1,6}-?\d+(?:\.\d+)?[A-Za-z]?(?![A-Za-z\d])")
KOREAN_MONTH = re.compile(r"(?<!\d)(1[0-2]|[1-9])월")
ENGLISH_MONTH = re.compile(r"\b(?:" + "|".join(m for m in MONTHS if m != "May")
                           + r")\b|\bMay(?=,? \d)|(?<=\d )May\b|(?<=\b[Ii]n )May\b|(?<=\b[Ss]ince )May\b")

YEAR = r"(?:1[89]|20)\d\d[a-z]?(?![\d년])"
NAME = r"(?:(?:van|von|de|der|den|di|la|le|del) )*[A-ZÀ-ÖØ-Þ가-힣][\w'’-]*"
NARRATIVE = re.compile(rf"(?P<name>{NAME})(?: et al\.?|\s?등|(?: and| &|\s?[와과]) {NAME})?(?:은|는|이|가|의)?,?\s?"
                       rf"\((?P<years>{YEAR}(?:[,;] ?{YEAR})*)\)")
PARENS = re.compile(r"\(([^()]*)\)")
CHUNK = re.compile(rf"^\s*(?:(?:see|cf\.|e\.g\.,?|also|예:)\s+)*(?P<name>[^\d=<>%:]*?)(?P<comma>,?)\s*(?P<years>{YEAR}(?:, ?{YEAR})*)")
BRACKETS = re.compile(r"\[(\d{1,3}(?:\s?[,\u2013-]\s?\d{1,3})*)\]")

SHARED_UNIT = re.compile(r"\s?(?:,|,? ?(?:and|or|to)|[-\u2013~]|[와과,])\s?")

# words that set how sure a statement is, and whether it is denied
CLAIM_WORDS = collections.OrderedDict([
    ("Hedges", re.compile(r"\b(?:may|might|could|possibl[ey]|probabl[ey]|perhaps|likely|suggest(?:s|ed|ing)?|appear(?:s|ed)?|"
                          r"seem(?:s|ed)?|tend(?:s|ed)? to|indicat(?:e|es|ed|ing))\b")),
    ("Negations", re.compile(r"\b(?:not|no(?!\.\s?\d)|none|never|neither|nor|cannot|without)\b|n['’]t\b", re.I)),
    ("Words of degree", re.compile(r"\b(?:some|many|most|mostly|mainly|largely|generally|usually|typically|often|sometimes|"
                                   r"partly|partially|in part|almost|nearly|contribut(?:e|es|ed|ing) to)\b", re.I)),
    ("Words of association", re.compile(r"\b(?:associat(?:ed|ion)|correlat(?:e|es|ed|ion)|relat(?:ed to|ionship)|linked (?:to|with))\b", re.I)),
    ("Words of cause", re.compile(r"\b(?:caus(?:e|es|ed|ing)|(?:result|stem)(?:s|ed|ing)? from|result(?:s|ed|ing)? in|le(?:ads?|d|ading) to|"
                                  r"(?:due|owing) to(?! the fact)|because of(?! the fact)|as a result of|attribut(?:ed|able) to|"
                                  r"driven by|responsible for)\b", re.I)),
    ("Strong claim words", re.compile(r"\b(?:demonstrat(?:e|es|ed|ing)|prov(?:e|es|ed|en|ing)|confirm(?:s|ed|ing)?|"
                                      r"establish(?:es|ed)?|clearly|undoubtedly|certainly|always)\b", re.I)),
])

Fact = collections.namedtuple("Fact", "value unit comp context pos")


def snippet(text, start, end, width=45):
    left, right = max(0, start - width), min(len(text), end + width)
    return ("…" if left else "") + text[left:right].strip() + ("…" if right < len(text) else "")


def first_author(name):
    return re.split(r" et al|\s?등$|,| and | & |·", name.strip())[0].strip().lower()


def callout_items(items):
    """Split the items of a callout and expand ranges: "2a–c" -> 2a, 2b, 2c; "2–4" -> 2, 3, 4."""
    out = []
    for dash, item in re.findall(r"([\u2013-]?)\s?(?<![A-Za-z])((?:[A-Z]?\d+(?:\.\d+)?)?[a-hA-H]?)(?![a-zA-Z\d])", re.sub(r"[()]", "", items)):
        if not item:
            continue
        number, letter = re.fullmatch(r"([A-Z]?\d+(?:\.\d+)?)?([a-hA-H]?)", item).groups()
        letter = letter.lower()
        if not number:                  # "2a–c", "2a, b": the letter belongs to the number before it
            number = out[-1][0]
        if dash:
            first, start = out[-1]
            if number == first and start and letter:
                out += [(number, chr(c)) for c in range(ord(start) + 1, ord(letter))]
            elif not start and not letter:
                a, b = (re.fullmatch(r"([A-Z]?)(\d+)", n) for n in (first, number))
                if a and b and a.group(1) == b.group(1):
                    out += [(a.group(1) + str(n), "") for n in range(int(a.group(2)) + 1, min(int(b.group(2)), int(a.group(2)) + 50))]
        out.append((number, letter))
    return [n + c for n, c in out]


def extract(paras):
    """Return the numbers, spelled-out numbers, labels, months, citations, and callouts of a list of paragraphs."""
    out = {k: [] for k in ("numbers", "words", "labels", "months", "citations", "callouts")}
    offset = 0
    for par in paras:
        par = re.sub(r"https?://\S+|\bdoi:\s?\S+|\b10\.\d{4,}/\S+", " ", par)
        text = par

        def add(kind, m, value, unit=None, comp=None):
            out[kind].append(Fact(value, unit, comp, snippet(par, m.start(), m.end()), offset + m.start()))

        def blank(m):
            return " " * (m.end() - m.start())

        def narrative(m):
            for y in re.findall(YEAR, m.group("years")):
                add("citations", m, (first_author(m.group("name")), y))
            return blank(m)

        def parenthetical(m):
            pieces = []
            for chunk in m.group(1).split(";"):
                c = CHUNK.match(chunk)
                name = c.group("name").strip() if c else ""
                hangul = re.search(r"[가-힣]", name)
                if (not name or not re.match(NAME, name) or name.split()[-1] in MONTHS
                        or (hangul and not c.group("comma"))):
                    pieces.append(chunk)
                    continue
                for y in re.findall(YEAR, c.group("years")):
                    add("citations", m, (first_author(name), y))
                pieces.append(" " * c.end() + chunk[c.end():])
            return "(" + ";".join(pieces) + ")"

        def bracket(m):
            for part in m.group(1).split(","):
                ends = [int(n) for n in re.findall(r"\d+", part)]
                for n in range(ends[0], ends[-1] + 1):
                    add("citations", m, (f"[{n}]", ""))
            return blank(m)

        def callout(m):
            word = m.group("plural") or m.group("single") or m.group("korean")
            for item in callout_items(m.group("items")):
                add("callouts", m, f"{CALLOUT_KIND[word[0].lower()]} {item}")
            return blank(m)

        def power(m):
            exponent = (m.group("caret") or m.group("script")).translate(PLAIN).lstrip("+")
            add("numbers", m, f"10^{exponent}", UNIT_OF.get(m.group("unit")))
            return blank(m)

        def isotope(m):
            add("labels", m, re.sub(r"^[Δ∆]", "Δ", m.group(0).replace(" ", "").translate(PLAIN)))
            return blank(m)

        def scripted(m):                # one character for one, so that positions stay the same
            plain = m.group(1) + m.group(2).translate(PLAIN)
            return m.group(0) if plain in UNIT_OF else plain

        text = CALLOUT.sub(callout, text)
        text = ISOTOPE.sub(isotope, POWER.sub(power, text))
        text = SCRIPTED.sub(scripted, text)
        text = NARRATIVE.sub(narrative, text)
        text = PARENS.sub(parenthetical, text)
        text = BRACKETS.sub(bracket, text)

        def month(m):
            add("months", m, int(m.group(1)) if m.re is KOREAN_MONTH else MONTHS.index(m.group(0)) + 1)
            return blank(m)

        def label(m):
            if m.group(0) in UNIT_OF:
                return m.group(0)       # "10 m2" is a number with a unit, and "per m2" names a unit
            add("labels", m, m.group(0))
            return blank(m)

        text = ENGLISH_MONTH.sub(month, KOREAN_MONTH.sub(month, text))
        text = IDENTIFIER.sub(label, text)

        shared = []
        found = list(NUMBER.finditer(text))
        for m, following in zip(found, found[1:] + [None]):
            value = m.group("num").replace(",", "")
            value = "0" + value if value.startswith(".") else value
            if m.group("scale"):
                value = format((Decimal(value) * SCALES[m.group("scale")]).normalize(), "f")
            unit = UNIT_OF.get(m.group("unit"))
            if m.group("unit") == "년" and len(value) == 4:
                unit = None             # a calendar year, not a duration
            shared.append(unit is None and following is not None and not re.fullmatch(r"(?:1[89]|20)\d\d", value)
                          and SHARED_UNIT.fullmatch(text[m.end():following.start()]) is not None)
            comp = (m.group("comp") or "").strip() or None
            add("numbers", m, ("-" if m.group("sign") else "") + value, unit, comp)
        first = len(out["numbers"]) - len(found)
        for k in range(len(found) - 2, -1, -1):     # "4 and 8%", "1.2–3.4 m": the unit belongs to both
            if shared[k]:
                out["numbers"][first + k] = out["numbers"][first + k]._replace(unit=out["numbers"][first + k + 1].unit)
        for m in WORD_NUMBER.finditer(text):
            value = int(WORDS[m.group("word").lower()])
            if m.group("tens"):
                value += int(WORDS[m.group("tens").lower()])
            add("words", m, str(value), UNIT_OF.get(m.group("unit")))
        offset += len(par) + 1
    out["citations"].sort(key=lambda f: f.pos)
    return out


def compare(source, revised):
    """Return an ordered dict: heading -> list of report lines."""
    a, b = extract(source), extract(revised)
    report = collections.OrderedDict()

    def note(heading, line):
        report.setdefault(heading, []).append(line)

    def one_way(kind, have, other, heading, show=str):
        known = {f.value for f in other}
        seen = set()
        for f in have:
            if f.value not in known and f.value not in seen:
                seen.add(f.value)
                note(f"{heading} ({kind})", f"{show(f.value)}   <<{f.context}>>")

    # numbers: digits may become words and the reverse
    all_a, all_b = a["numbers"] + a["words"], b["numbers"] + b["words"]
    one_way("numbers", a["numbers"], all_b, "Missing from the revision")
    one_way("numbers", b["numbers"], all_a, "Not in the source")
    one_way("numbers in words", [f for f in a["words"] if f.value != "1"], all_b, "Missing from the revision")
    if not any(re.search(r"[가-힣]", p) for p in source):   # Korean number words (두, 세) are not read
        one_way("numbers in words", [f for f in b["words"] if f.value != "1"], all_a, "Not in the source")
    one_way("labels", a["labels"], b["labels"], "Missing from the revision")
    one_way("labels", b["labels"], a["labels"], "Not in the source")
    one_way("figures, tables, and equations", a["callouts"], b["callouts"], "Missing from the revision")
    one_way("figures, tables, and equations", b["callouts"], a["callouts"], "Not in the source")
    one_way("months", a["months"], b["months"], "Missing from the revision", lambda n: MONTHS[n - 1])
    one_way("months", b["months"], a["months"], "Not in the source", lambda n: MONTHS[n - 1])

    # citations: a Korean author name can only be matched by its year
    def korean(f):
        return re.search(r"[가-힣]", f.value[0])

    years_a = {f.value[1] for f in a["citations"] if korean(f)}
    years_b = {f.value[1] for f in b["citations"]}
    cites_a = [f for f in a["citations"] if not (korean(f) and f.value[1] in years_b)]
    names_a = {f.value for f in a["citations"]}
    cites_b = [f for f in b["citations"] if f.value in names_a or f.value[1] not in years_a]

    def cite(v):
        return " ".join(v).strip()

    one_way("citations", cites_a, b["citations"], "Missing from the revision", cite)
    one_way("citations", cites_b, a["citations"], "Not in the source", cite)

    # citations and callouts: how often each occurs, and in which order
    korean_years = {f.value[1] for f in a["citations"] if korean(f)}

    def cite_key(f):
        return f"({f.value[1]})" if f.value[1] in korean_years else cite(f.value)

    for kind, key in (("citations", cite_key), ("callouts", lambda f: f.value)):
        in_a, in_b = ([(key(f), f.pos) for f in facts[kind]] for facts in (a, b))
        n_a, n_b = (collections.Counter(k for k, _ in x) for x in (in_a, in_b))
        for k in n_a:
            if n_b[k] and n_a[k] != n_b[k]:
                note(f"Used a different number of times ({kind})", f"{k}: {n_a[k]} -> {n_b[k]}")
        pos_a, pos_b = ({k: p for k, p in x if n_a[k] == n_b[k] == 1} for x in (in_a, in_b))
        # items inside one pair of parentheses share a position, so sorting them differently is not reported
        moved = {k for k in pos_a for other in pos_a
                 if (pos_a[k] - pos_a[other]) * (pos_b[k] - pos_b[other]) < 0}
        if moved:
            note(f"Order differs ({kind}; check that each still supports the same statement)",
                 " -> ".join("; ".join(sorted(moved, key=p.get)) for p in (pos_a, pos_b)))

    # the same value with another unit or comparison sign
    def by_value(facts, field):
        d = collections.defaultdict(set)
        for f in facts:
            d[f.value].add(getattr(f, field))
        return d

    for field, heading in (("unit", "Unit differs"), ("comp", "Comparison sign differs")):
        in_a, in_b = by_value(all_a, field), by_value(all_b, field)
        for value in in_a:
            if value not in in_b:
                continue
            before, after = in_a[value] - {None}, in_b[value] - {None}
            if field == "comp" and not (before and after):
                continue                # a sign may be written in words
            if before != after:
                context = next(f.context for f in all_b if f.value == value)
                note(heading, f"{value}: {', '.join(sorted(before)) or 'none'} -> "
                              f"{', '.join(sorted(after)) or 'none'}   <<{context}>>")

    # values used once in both texts but in another order: two results may have been swapped
    count_a = collections.Counter(f.value for f in all_a)
    count_b = collections.Counter(f.value for f in all_b)
    once = {v for v in count_a if count_a[v] == 1 and count_b[v] == 1}
    order_a = [f.value for f in sorted(all_a, key=lambda f: f.pos) if f.value in once]
    order_b = [f.value for f in sorted(all_b, key=lambda f: f.pos) if f.value in once]
    if order_a != order_b:
        note("Order of values differs (check that each value still belongs to the same group)",
             f"{', '.join(order_a)} -> {', '.join(order_b)}")
    for value in count_a:
        if count_b[value] and count_a[value] > count_b[value]:
            note("Value used fewer times than in the source", f"{value}: {count_a[value]} -> {count_b[value]}")

    # words that carry certainty, denial, degree, association, or cause: a different count is a reason to reread, not an error
    if not any(re.search(r"[가-힣]", p) for p in source + revised):
        for name, pattern in CLAIM_WORDS.items():
            n_a, n_b = (collections.Counter(m.group(0).lower() for p in paras for m in pattern.finditer(p))
                        for paras in (source, revised))
            if sum(n_a.values()) != sum(n_b.values()):
                detail = ", ".join(f"{w} {n_a[w]} -> {n_b[w]}" for w in sorted(set(n_a) | set(n_b)) if n_a[w] != n_b[w])
                note("Claim strength may differ (reread these statements)",
                     f"{name}: {sum(n_a.values())} -> {sum(n_b.values())} ({detail})")
    return a, b, report


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source")
    ap.add_argument("revised")
    args = ap.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    try:
        source, revised = (body_only(read_text(p, tables=True)) for p in (args.source, args.revised))
    except Exception as e:
        print(f"Cannot read the files: {e}", file=sys.stderr)
        return 2
    a, b, report = compare(source, revised)
    for name, facts, paras in (("Source", a, source), ("Revised", b, revised)):
        print(f"{name}: {sum(len(p.split()) for p in paras)} words, {len(facts['numbers'])} numbers, "
              f"{len(facts['labels'])} labels, {len(facts['citations'])} citations, {len(facts['callouts'])} callouts")
    print()
    for heading, lines in report.items():
        print(f"== {heading}: {len(lines)}")
        for line in lines:
            print("   " + line)
        print()
    if not report:
        print("No difference found in the items that this script compares.")
    print("Not checked: what each value or citation refers to, Korean number words, conditions, scope, and meaning. "
          "Read both texts.")
    return 1 if report else 0


if __name__ == "__main__":
    sys.exit(main())
