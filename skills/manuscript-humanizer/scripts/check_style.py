# -*- coding: utf-8 -*-
"""Mechanical style check for English manuscript prose.

Flags surface patterns that a language editor routinely changes, and stock phrases common in AI-drafted text.
It never edits the file. Look at each flagged sentence, and keep the construction when it is right.
It is not an AI detector: people use all of these patterns too.

Usage:
    python check_style.py <file.md | file.txt | file.docx> [--max-per-rule N] [--all]

By default the reference list (everything after a "References" heading) is skipped and at most
12 examples are printed per rule. --all prints every hit.
"""
import argparse
import collections
import io
import re
import sys
import zipfile

STOP_HEADINGS = ("references", "reference list", "references cited", "literature cited", "works cited", "bibliography",
                 "참고문헌", "참고 문헌", "인용문헌", "인용 문헌")
ABBREV = r"(?:et al|Fig|Figs|Eq|Eqs|e\.g|i\.e|vs|cf|ca|approx|Art|Arts|No|Nos|Dr|Prof|Inc|Ltd|Co|St|Sect|Vol|pp|p)"

INFORMAL = [
    (r"\babout (?=\d|half|one|two|three|four|five|six|seven|eight|nine|ten|a (?:third|quarter))", "approximately"),
    (r"(?<=[\d%²]) against (?=\d)", "compared with / versus"),
    (r"\bstands? in for\b", "represents"),
    (r"\b(?:take|takes|took|taken|taking) [^.;:]{1,40}? into account\b", "consider"),
    (r"\bwith(?:out)? regard to\b", "regarding / considering"),
    (r"\ba mix of\b", "a combination of"),
    (r"\btold apart\b|\btell apart\b", "distinguished"),
    (r"\bgrew out of\b", "was developed from"),
    (r"\blets\b", "allows"),
    (r"\bon the basis of\b", "based on"),
    (r"\bas well\b(?! as)", "also (before the verb)"),
    (r"\bdoes (?:improve|show|reduce|increase)\b", "drop the emphatic 'does'"),
    (r"\bbear(?:s)? on\b", "concern(s) / relate(s) to"),
    (r"\bget(?:s|ting)?\b|\bgot\b", "obtain / become"),
    (r"\ba lot of\b|\blots of\b", "many / much"),
    (r"\bon request\b", "upon request"),
    (r"\b(?:kept|keeps) (?:its|their|the)\b", "maintained / retains"),
    (r"\b(?:can't|don't|doesn't|isn't|aren't|won't|it's|didn't|wasn't|weren't)\b", "no contractions"),
]
STOCK = [
    (r"\bplay(?:s|ed|ing)? an? (?:\w+ ){1,2}role\b", "say what it does"),
    (r"\b(?:crucial|pivotal|vital|paramount|multifaceted|seamless(?:ly)?|holistic(?:ally)?|intricate|nuanced|meticulous(?:ly)?)\b(?! role\b)", "name the fact that makes it so"),
    (r"\bunderscor(?:e|es|ed|ing)\b|\bhighlight(?:s|ed|ing)? the (?:importance|need|value|potential|significance|role)\b", "state the point directly"),
    (r"\bshed(?:s|ding)? (?:\w+ )?light on\b|\bpav(?:e|es|ed|ing) the way\b|\btestament to\b", "state the finding"),
    (r"\b(?:delv(?:e|es|ed|ing)|leverag(?:es|ed|ing)|showcas(?:e|es|ed|ing)|bolster(?:s|ed|ing)?)\b", "use a plain verb"),
    (r"\b(?:evolving|policy|regulatory|research) landscape\b", "name the field or the change"),
    (r"\b(?:serv(?:es|ed)|st(?:ands|ood)) as an?\b|\bboast(?:s|ed)\b", "use 'is' or 'has' if nothing is lost"),
    (r"\bgrowing body of\b|\b(?:studies|research) (?:has|have) shown\b(?![^.]*\(\w[^)]*\d{4})", "cite the studies"),
    (r"\bit is (?:important|worth|crucial|essential|interesting) (?:to note|noting|to emphasi[sz]e|to mention)\b|\bin today's\b", "delete the framing"),
    (r"\b(?:further|more|future) (?:research|studies|work) (?:is|are) (?:needed|required|warranted)\.", "name the study that is needed"),
    (r"\b(?:has|have) (?:important|significant|profound|far-reaching) implications\b", "name the implication"),
]
OPENERS = "Notably|Importantly|Interestingly|Remarkably|Strikingly|Surprisingly|Crucially|Significantly|Overall|Ultimately"
WORDY = [
    (r"\b(?:due to|owing to|because of) the fact that\b", "because"),
    (r"\b(?:despite|in spite of) the fact that\b", "although"),
    (r"\b(?:is|are|was|were) able to\b", "can / could"),
    (r"\b(?:has|have|had) an? (?:effect|impact|influence) on\b", "affect(s) / affected"),
]
ACTIONS = ("analysis|assessment|calculation|classification|comparison|estimation|evaluation|examination|inspection|"
           "investigation|measurement|observation|review")
BURIED = (rf"\b(?:{ACTIONS}|analyses|(?:{ACTIONS})s)\b(?: (?!(?:and|but|that|which|was|were|is|are)\b)[\w-]+){{0,6}} (?:was|were) "
          r"(?:conducted|performed|carried out|undertaken|made)\b"
          rf"|\b(?:conducted|performed|carried out|undertook|made) (?:an?|the) (?:\w+ )?(?:{ACTIONS}) of\b")
STUDY_VERBS = ("use|define|combine|ask|design|compare|test|apply|estimate|reconstruct|check|draw|compute|"
               "calculate|collect|select|examine|analyze|analyse|measure|classify|record|exclude")
SPELLED_10_PLUS = ("ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|"
                   "forty|fifty|sixty|seventy|eighty|ninety")
FRONTED = ("Read|Used|Seen|Taken|Given|Compared|Applied|Viewed|Measured|Considered|Lacking|Using|Having|Being|Looking")
# any other participle followed by a preposition or adverb: "Placed by the door, the logger…"
FRONTED_ANY = (r"(?:[A-Z][a-z]*[a-df-z]ed|Built|Drawn|Driven|Found|Grown|Held|Hidden|Kept|Known|Left|Made|Shown|Written)"
               r" (?:alone|together|overnight|daily|as|at|against|along|among|around|behind|below|above|beside|between|by|"
               r"for|from|in|inside|into|near|on|outside|over|through|to|under|with|within|without)\b")
PREFIXES = ("sub|pre|non|re|multi|co|inter|intra|semi|anti|post|over|under")


W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
# text that is not part of the current document: tracked deletions, the old place of a tracked move, and the
# duplicate copy of a text box that Word stores for older versions
SKIP_TAGS = (W + "del", W + "moveFrom", "{http://schemas.openxmlformats.org/markup-compatibility/2006}Fallback")


def docx_text(node):
    """Return the current text below a node, with tracked changes accepted."""
    if node.tag in SKIP_TAGS:
        return ""
    if node.tag == W + "t":
        return node.text or ""
    if node.tag in (W + "tab", W + "br"):
        return " "
    return "".join(docx_text(child) for child in node)


def docx_paragraphs(node, tables=False):
    """Yield the paragraphs below a node, including those inside content controls."""
    for el in node:
        if el.tag == W + "p":
            yield docx_text(el).strip()
        elif el.tag == W + "tbl":
            if tables:                  # tables are not prose, but their numbers matter in a comparison
                for cell in el.iter(W + "tc"):
                    yield from docx_paragraphs(cell)
        elif el.tag in SKIP_TAGS:
            continue
        elif el.tag == W + "sdt":
            gallery = el.find(f"{W}sdtPr/{W}docPartObj/{W}docPartGallery")
            if gallery is not None and gallery.get(W + "val") == "Table of Contents":
                continue
            content = el.find(W + "sdtContent")
            if content is not None:
                yield from docx_paragraphs(content, tables)
        elif el.tag in (W + "ins", W + "moveTo", W + "customXml"):
            yield from docx_paragraphs(el, tables)


def read_text(path, tables=False):
    """Return a list of paragraphs (prose only, unless tables is true)."""
    if path.lower().endswith(".docx"):
        from xml.etree import ElementTree as ET
        with zipfile.ZipFile(path) as z:
            root = ET.fromstring(z.read("word/document.xml"))
        return [p for p in docx_paragraphs(root.find(W + "body"), tables) if p]
    with io.open(path, encoding="utf-8-sig") as f:
        raw = f.read()
    raw = re.sub(r"(?m)^(#{1,6}\s.*)$", r"\n\1\n", raw)       # a heading is a block of its own
    paras = []
    for block in re.split(r"\n\s*\n", raw):
        b = block.strip()
        if not b or b.startswith(("![", "```", "<", "---", "$$")) or (b.startswith("|") and not tables):
            continue
        b = re.sub(r"^#{1,6}\s+", "", b)
        b = re.sub(r"\*\*|__|(?<!\*)\*(?!\*)|`", "", b)
        b = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", b)
        paras.append(re.sub(r"\s+", " ", b))
    return paras


def is_reference_heading(par):
    """True for 'References', '7. References', 'VII. REFERENCES', '7 References:' and similar headings."""
    head = re.sub(r"^(?:\d+(?:\.\d+)*|[IVX]+)[.)]?\s+", "", par.strip())
    return head.lower().rstrip(".: ") in STOP_HEADINGS


def body_only(paras):
    out = []
    for p in paras:
        if is_reference_heading(p):
            break
        out.append(p)
    return out


def sentences(par):
    protected = re.sub(rf"\b({ABBREV})\.", lambda m: m.group(1) + "\u2024", par)
    protected = re.sub(r"\b([A-Z])\.(?=\s|[A-Z,])", "\\1\u2024", protected)       # initials
    parts = re.split(r"(?<=[.?!])\s+(?=[\"“(]?[A-Z0-9])", protected)
    return [s.replace("\u2024", ".").strip() for s in parts if s.strip()]


def strip_parens(s):
    prev = None
    while prev != s:
        prev = s
        s = re.sub(r"\([^()]*\)", "", s)
    return s


def is_prose(s):
    return len(s.split()) >= 3 and s[-1] in ".?!" and not re.match(r"^(Fig\.|Table|Note:|Keywords)", s)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path")
    ap.add_argument("--max-per-rule", type=int, default=12)
    ap.add_argument("--all", action="store_true")
    a = ap.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    paras = body_only(read_text(a.path))
    hits = collections.OrderedDict()

    def flag(rule, par_no, sent, note=""):
        hits.setdefault(rule, []).append((par_no, sent, note))

    n_sent = n_words = 0
    additive = None             # paragraph of the last additive opener
    for i, par in enumerate(paras, 1):
        for s in sentences(par):
            if not is_prose(s):
                continue
            n_sent += 1
            words = s.split()
            n_words += len(words)
            bare = strip_parens(s)
            if re.match(r"^(And|But|Yet|So|Or|Nor)\b[ ,]", s):
                flag("R1 sentence starts with a conjunction (use However, / Therefore, / Thus, or join the clauses)", i, s)
            if "," in s[:90] and (re.match(rf"^({FRONTED})\b (?!that\b)", s)
                                  or re.match(rf"^(?!Based on\b){FRONTED_ANY}", s)):
                flag("R2 fronted participle (check its subject; prefer 'When…' / 'Because…' with a full clause)", i, s)
            colon = re.search(r"(?<![\d]):(?!\d)\s", bare)
            if colon and not re.search(r":\s*\(?(?:1|i|a)\)", bare):
                flag("R3 colon inside a sentence (keep only before a list, definition or quotation)", i, s)
            n_semi = bare.count(";")
            if n_semi >= 2:
                flag("R4 two or more semicolons outside parentheses (split the sentence)", i, s, f"{n_semi} semicolons")
            if re.search(r", so\b(?! that)", bare):
                flag("R5 ', so' as a connector (use '; therefore,' or a new sentence)", i, s)
            m = re.search(r"\b[\w%²°'’–-]+, (?!(?:without|with|which|but|and|or|while|whereas|including|being|where|when|as|in|on|at|"
                          r"for|to|by|from|the|a|an|not|so|yet|that|if|although|because)\b)"
                          r"(?:[\w%²°'’–-]+ ){0,2}[\w%²°'’–-]+ (?:and|or) [\w%²°'’–-]+", bare)
            if m and not re.search(r", (?:and|or) ", m.group(0)):
                flag("R6 possible missing serial comma (A, B, and C)", i, s, m.group(0))
            # a short introductory phrase running straight into the subject: "In winter the heating…", "At noon the readings…"
            m = re.match(r"^(In|At|On|For|Under|Among|From|Since|During|After|Before|Within|Across) "
                         r"((?!(?:of|in|on|at|to|for|with|by|from|that|which)\b)[^\s,;:]+ ){1,4}"
                         r"(the|a|an|we|it|this|these|they|both|all|no|most) [a-z]", bare)
            if m:
                flag("R7 possible missing comma after an introductory phrase", i, s, m.group(0)[:60])
            if re.match(r"^(Meanwhile|However|Therefore|Thus|Hence|Moreover|Furthermore|Consequently|Nevertheless|Instead|"
                        r"Accordingly|Finally|First|Second|Third|Fourth|Fifth) (?!,)[a-zA-Z]", s) and not re.match(r"^(First|Second|Third|Fourth|Fifth) (?:is|was|are|were)\b", s):
                flag("R7 possible missing comma after an introductory phrase", i, s, s.split()[0])
            for pat, better in INFORMAL:
                for m in re.finditer(pat, s, flags=re.I):
                    flag("R8 informal or idiomatic wording (prefer the plain formal word)", i, s, f"'{m.group(0).strip()}' -> {better}")
            for pat, better in STOCK:
                for m in re.finditer(pat, s, flags=re.I):
                    flag("R14 stock phrase (say what it does, or cut it)", i, s, f"'{m.group(0).strip()}' -> {better}")
            m = (re.search(r"[a-z%\d]+, (?:and )?not (?!least\b|to mention\b|all\b|every\b)[a-z][^,.;]*(?=[.;,])", bare)
                 or re.search(r"\bnot (?:just|only|merely|simply)\b[^.]*?(?:\bbut\b|; it\b)", bare, flags=re.I))
            if m:
                flag("R15 contrast ending or 'not only… but' (keep only if readers would assume the rejected half)", i, s, m.group(0)[:60])
            m = re.search(r", (?:thereby |thus )?(?:highlighting|underscoring|emphasi[sz]ing|demonstrating|showcasing|reflecting|"
                          r"reinforcing|ensuring|fostering|suggesting|indicating|illustrating) ", bare)
            if m:
                flag("R16 trailing -ing comment (cut it, or use 'which suggests…' or a new sentence)", i, s, m.group(0).strip(", "))
            if "\u2014" in bare or re.search(r"\s\u2013\s", bare):
                flag("R17 dash used as a connector (use a comma, parentheses, or a new sentence)", i, s)
            if re.match(r"^(Moreover|Furthermore|Additionally|In addition)\b", s):
                if additive == i:
                    flag("R18 second additive opener in the same paragraph (reorder or merge the sentences)", i, s)
                additive = i
            m = re.match(rf"^(?:{OPENERS}),", s)
            if m:
                flag("R19 evaluative opener (delete it, or give the reason; keep 'Overall' before a total)", i, s, m.group(0))
            for pat, better in WORDY:
                for m in re.finditer(pat, s, flags=re.I):
                    flag("R20 wordy phrase", i, s, f"'{m.group(0)}' -> {better}")
            m = re.search(BURIED, bare, flags=re.I)
            if m:
                flag("R21 action hidden in a noun (use the verb: 'we compared', 'were inspected')", i, s, m.group(0)[:60])
            if re.search(r"\bArts?\.\s*\d", bare):
                flag("R9 abbreviation in running text (write 'Article')", i, s)
            if re.match(r"^\d", s):
                flag("R10 sentence starts with a numeral (spell it out or recast)", i, s)
            m = re.search(rf"(?<!^)\b({SPELLED_10_PLUS})\b(?!-)", s[1:], flags=re.I)
            if m:
                flag("R10 number of 10 or more spelled out mid-sentence (use numerals)", i, s, m.group(1))
            m = re.search(rf"\b[Ww]e ({STUDY_VERBS})\b", s)
            if m:
                flag("R11 present tense for the study's own work (use the past tense for methods and results)", i, s, m.group(0))
            if len(words) <= 4:
                flag("R12 very short sentence (name the subject and link it to the previous sentence)", i, s)
            if len(strip_parens(s).split()) > 45:
                flag("R13 sentence longer than 45 words outside parentheses (consider splitting)", i, s, f"{len(strip_parens(s).split())} words")

    # term consistency across the whole text
    text = " ".join(paras)
    cons = []
    hyph = collections.Counter(w.lower() for w in re.findall(r"\b[A-Za-z]+(?:-[A-Za-z]+)+\b", text))
    low = text.lower()
    for term, n in sorted(hyph.items()):
        open_form, closed = term.replace("-", " "), term.replace("-", "")
        n_open = len(re.findall(rf"\b{re.escape(open_form)}\b", low))
        n_closed = len(re.findall(rf"\b{re.escape(closed)}\b", low))
        if n_open or n_closed:
            cons.append(f"'{term}' x{n} also written " + ", ".join(
                f"'{v}' x{k}" for v, k in ((open_form, n_open), (closed, n_closed)) if k))
    for label in ("rule", "grade", "stage", "section", "table", "step", "phase", "model", "scenario", "zone"):
        lo = len(re.findall(rf"(?<![.?!] )\b{label} [A-Z0-9]\b", text))
        up = len(re.findall(rf"(?<![.?!] )(?<!^)\b{label.capitalize()} [A-Z0-9]\b", text))
        if lo and up:
            cons.append(f"'{label} X' x{lo} and '{label.capitalize()} X' x{up} (pick one)")
    pref = sorted({w.lower() for w in re.findall(rf"\b(?:{PREFIXES})-[a-z]+\b", text, flags=re.I)})

    print(f"File: {a.path}")
    print(f"Prose checked: {len(paras)} paragraphs, {n_sent} sentences, {n_words} words (reference list skipped)\n")
    total = 0
    for rule, items in hits.items():
        total += len(items)
        print(f"== {rule}: {len(items)}")
        shown = items if a.all else items[:a.max_per_rule]
        for par_no, sent, note in shown:
            text_out = sent if len(sent) <= 230 else sent[:227] + "…"
            print(f"   [par {par_no}] {text_out}" + (f"   <<{note}>>" if note else ""))
        if len(items) > len(shown):
            print(f"   … {len(items) - len(shown)} more (use --all)")
        print()
    print(f"== Term consistency: {len(cons)}")
    for c in cons:
        print("   " + c)
    if pref:
        print(f"\n== Hyphenated prefixes ({len(pref)}; American usage usually closes them: subsample, cutoff, nonlinear)")
        print("   " + ", ".join(pref))
    print(f"\nTotal flags: {total} in {n_sent} sentences ({(total / n_sent if n_sent else 0):.2f} per sentence)")
    print("Not checked by this script: missing articles, ambiguous terms, forced triads, tense by section, meaning. See SKILL.md.")
    print("To check that no number, citation, or callout moved, run compare_facts.py <source> <revised>.")


if __name__ == "__main__":
    main()
