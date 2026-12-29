# -*- coding: utf-8 -*-
"""Tests for the two scripts. Run from the repository root: python -m unittest discover tests

All sentences are invented and describe a fictitious study of display cases in a museum.
"""
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "manuscript-humanizer", "scripts")
sys.path.insert(0, SCRIPTS)
import check_style  # noqa: E402
import compare_facts  # noqa: E402

W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'


def para(text):
    return f"<w:p><w:r><w:t>{text}</w:t></w:r></w:p>"


class Files(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)

    def path(self, name, text):
        p = os.path.join(self.dir.name, name)
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
        return p

    def docx(self, body):
        p = os.path.join(self.dir.name, "a.docx")
        with zipfile.ZipFile(p, "w") as z:
            z.writestr("word/document.xml", f"<w:document {W}><w:body>{body}</w:body></w:document>")
        return p

    def run_script(self, script, *args):
        r = subprocess.run([sys.executable, os.path.join(SCRIPTS, script), *args], capture_output=True, encoding="utf-8")
        self.assertEqual(r.stderr, "")
        return r


class CheckStyle(Files):
    def flags(self, text):
        return self.run_script("check_style.py", self.path("a.md", text)).stdout

    def test_reference_headings(self):
        for h in ("References", "7. References", "7 REFERENCES", "VII. References", "References:", "Literature Cited", "참고문헌"):
            self.assertTrue(check_style.is_reference_heading(h), h)
        for h in ("References to earlier surveys", "7. Results", "Referees"):
            self.assertFalse(check_style.is_reference_heading(h), h)

    def test_numbered_reference_list_is_skipped(self):
        for gap in ("\n", "\n\n"):
            out = self.flags(f"The loggers were calibrated in March.\n\n## 7. References{gap}And this is a cited title.\n")
            self.assertNotIn("R1 ", out)

    def test_tracked_move_and_content_control(self):
        p = self.docx("<w:p><w:moveFrom><w:r><w:t>But the old place. </w:t></w:r></w:moveFrom>"
                      "<w:r><w:t>The new place.</w:t></w:r></w:p>"
                      f"<w:sdt><w:sdtContent>{para('The seals were replaced.')}</w:sdtContent></w:sdt>"
                      f"<w:tbl><w:tr><w:tc>{para('52 cases')}</w:tc></w:tr></w:tbl>")
        self.assertEqual(check_style.read_text(p), ["The new place.", "The seals were replaced."])
        self.assertIn("52 cases", check_style.read_text(p, tables=True))

    def test_table_of_contents_is_skipped(self):
        p = self.docx('<w:sdt><w:sdtPr><w:docPartObj><w:docPartGallery w:val="Table of Contents"/></w:docPartObj></w:sdtPr>'
                      f"<w:sdtContent>{para('References')}</w:sdtContent></w:sdt>{para('The seals were replaced.')}")
        self.assertEqual(check_style.body_only(check_style.read_text(p)), ["The seals were replaced."])

    def test_fronted_participle(self):
        for s in ("Placed by the door, the logger missed leaks.", "Used alone, the alarm missed slow drift.",
                  "Kept in the dark, the paper did not fade."):
            self.assertIn("R2 ", self.flags(s), s)
        for s in ("Based on hourly readings, we computed the drift.", "Indeed, the logger missed leaks.",
                  "The logger, placed by the door, missed leaks.", "Speed in the duct, however, was constant."):
            self.assertNotIn("R2 ", self.flags(s), s)

    def test_literal_landscape(self):
        self.assertNotIn("R14", self.flags("The current landscape around the museum is dominated by pine."))
        self.assertIn("R14", self.flags("The survey describes the evolving landscape of museum storage."))

    def test_openers_padding_and_hidden_actions(self):
        for rule, s in (("R19", "Notably, the oldest gaskets failed first."),
                        ("R20", "The room was closed due to the fact that the heating failed."),
                        ("R20", "The lid type had an effect on the readings."),
                        ("R21", "An analysis of the hourly readings was conducted in June."),
                        ("R21", "We performed a comparison of the two wings."),
                        ("R14", "The gasket serves as a barrier to dust.")):
            self.assertIn(rule + " ", self.flags(s), s)
        for s in ("The oldest gaskets notably failed first.", "Surprisingly, the oldest gaskets failed last.",
                  "The staff were able to replace two seals.", "The analysis shows that the visits were made in June.",
                  "The staff conducted the visits in June."):
            for rule in ("R19", "R20", "R21"):
                self.assertNotIn(rule, self.flags(s), s)


class CompareFacts(Files):
    def report(self, source, revised):
        return compare_facts.compare([source], [revised])[2]

    def same(self, source, revised):
        self.assertEqual(dict(self.report(source, revised)), {})

    def differs(self, source, revised, *expected):
        text = "\n".join(h + "\n" + "\n".join(v) for h, v in self.report(source, revised).items())
        for e in expected:
            self.assertIn(e, text)

    def test_equivalent_forms(self):
        self.same("In 2015–2018 it stored 9,400 readings.", "From 2015 to 2018, it stored 9400 readings.")
        self.same("The filter cut the alarms to 3, 5 and 9.", "The filter reduced the alarms to three, five, and nine.")
        self.same("twelve of the loggers", "12 of the loggers")
        self.same("a 10-min interval for 4 yr", "an interval of 10 minutes for four years")
        self.same("Fading slowed (Hart et al., 2021; Lee & Moss 2019a).", "Hart et al. (2021) and Lee and Moss (2019a) reported this.")
        self.same("Fading slowed [3–5].", "Fading slowed [3,4,5].")
        self.same("The change was −0.3 °C.", "The change was -0.3 °C.")

    def test_units(self):
        self.same("The room was 10 m2 and the site 3 km2.", "The room was 10 m² and the site 3 km².")
        self.same("We used 4% and 8%.", "We used 4 and 8%.")
        self.same("The gap was 1.2–3.4 mm.", "The gap was 1.2 mm to 3.4 mm.")

    def test_changed_number(self):
        self.differs("The loggers failed in 14 of the 52 cases.", "The loggers failed in 41 of the 52 cases.",
                     "Missing from the revision (numbers)\n14", "Not in the source (numbers)\n41")

    def test_lost_sign_and_precision(self):
        self.differs("The change was −0.3 °C.", "The change was 0.3 °C.", "-0.3")
        self.differs("The mean was 5.0 mm.", "The mean was 5 mm.", "5.0")

    def test_unit_and_comparison(self):
        self.differs("The limit was 5%.", "The limit was 5 percentage points.", "Unit differs", "5: % -> percentage point")
        self.differs("(p < 0.05)", "(p > 0.05)", "Comparison sign differs", "0.05: < -> >")

    def test_swapped_values(self):
        self.differs("The values were 4% in sealed cases and 7% in open cases.",
                     "The values were 7% in sealed cases and 4% in open cases.", "Order of values differs")

    def test_citations(self):
        self.differs("Fading slowed (Hart et al., 2021).", "Fading slowed (Hart et al., 2012).",
                     "Missing from the revision (citations)\nhart 2021", "Not in the source (citations)\nhart 2012")
        self.differs("Fading slowed.", "Fading slowed (Moss, 2019).", "Not in the source (citations)\nmoss 2019")

    def test_year_in_parentheses_is_not_a_citation(self):
        self.same("The loggers were replaced (March 2019).", "The loggers were replaced in March 2019.")

    def test_labels(self):
        self.differs("Two cases failed (C04, C17).", "Two cases failed (C04, C71).", "C17", "C71")

    def test_callouts(self):
        self.same("Drift fell (Fig. 2a–c; Table 1).", "Drift fell (Figure 2a, b, and c; Table 1).")
        self.same("Drift fell (Figs. 2–4).", "Drift fell (Figures 2, 3, and 4).")
        self.same("Drift fell (Fig. S2) as in Eq. (3).", "Drift fell (Figure S2) as in Equation 3.")
        self.same("그림 2a와 표 1에 정리하였다.", "Fig. 2a and Table 1 list the results.")
        self.differs("Drift fell (Fig. 2a).", "Drift fell (Fig. 2b).", "Figure 2a", "Figure 2b")
        self.differs("Drift fell (Fig. 2) and rose (Fig. 5).", "Drift fell (Fig. 5) and rose (Fig. 2).",
                     "Order differs (callouts", "Figure 2; Figure 5 -> Figure 5; Figure 2")
        self.differs("Drift fell (Fig. 2). It rose later (Fig. 2).", "Drift fell. It rose later (Fig. 2).", "Figure 2: 2 -> 1")

    def test_callout_does_not_swallow_a_number(self):
        for source in ("As shown in Fig. 2, 14 cases failed.", "As shown in Fig. 2 and 14 other records, the seals failed.",
                       "In Figs. 2 and 3, 14 cases failed."):
            numbers = [f.value for f in compare_facts.extract([source])["numbers"]]
            self.assertEqual(numbers, ["14"], source)
        self.assertEqual(compare_facts.extract(["두 방식 3개와 대표 5명"])["callouts"], [])

    def test_repeated_and_swapped_citations(self):
        self.differs("A fell (Hart et al., 2021). B rose (Hart et al., 2021).", "A fell. B rose (Hart et al., 2021).",
                     "hart 2021: 2 -> 1")
        self.differs("A fell (Hart, 2021). B rose (Moss, 2019).", "A fell (Moss, 2019). B rose (Hart, 2021).",
                     "Order differs (citations", "hart 2021; moss 2019 -> moss 2019; hart 2021")
        self.same("A fell (Hart, 2021; Moss, 2019).", "A fell (Moss, 2019; Hart, 2021).")
        self.same("A는 줄었다(김하늘, 2020). B는 늘었다(김하늘, 2020).", "A fell (Kim, 2020). B rose (Kim, 2020).")
        self.differs("A는 줄었다(김하늘, 2020). B는 늘었다(김하늘, 2020).", "A fell. B rose (Kim, 2020).", "(2020): 2 -> 1")

    def test_powers_and_scripts(self):
        self.same("The rate was 3 × 10⁻³ mm.", "The rate was 3 × 10^-3 mm.")
        self.same("The load was 5 kg ha⁻¹.", "The load was 5 kg ha-1.")
        self.same("The room was 10 m² and dust fell per m².", "The room was 10 m2 and dust fell per m2.")
        self.same("δ¹⁵N rose.", "δ15N rose.")
        self.differs("The rate was 10⁻³ mm.", "The rate was 10⁻⁵ mm.", "10^-3", "10^-5")
        self.differs("The load was 5 kg ha⁻¹.", "The load was 5 kg ha⁻².", "ha-1", "ha-2")
        self.differs("δ15N and δ18O rose.", "δ15N and δ18N rose.", "δ18O", "δ18N")

    def test_claim_strength(self):
        self.differs("Old seals may cause drift.", "Old seals cause drift.", "Hedges: 1 -> 0 (may 1 -> 0)")
        self.differs("The lid did not affect drift.", "The lid affected drift.", "Negations: 1 -> 0")
        self.differs("The readings suggest a link.", "The readings demonstrate a link.", "Hedges: 1 -> 0", "Strong claim words: 0 -> 1")
        self.same("Old seals may leak.", "Old seals might leak.")
        self.differs("The readings indicate that seals leak.", "The readings show that seals leak.", "Hedges: 1 -> 0")

    def test_association_cause_and_degree(self):
        for source, revised, expected in (
                ("Drift was associated with seal age.", "Drift resulted from seal age.", "Words of association: 1 -> 0"),
                ("Seal age was related to drift.", "Seal age led to drift.", "Words of cause: 0 -> 1"),
                ("Drift can be attributed in part to seal age.", "Drift can be attributed to seal age.", "Words of degree: 1 -> 0"),
                ("There is some evidence that old seals leak.", "There is evidence that old seals leak.", "some 1 -> 0"),
                ("Most cases in our sample drifted.", "The cases in our sample drifted.", "most 1 -> 0"),
                ("Seals generally fail in winter.", "Seals fail in winter.", "generally 1 -> 0"),
                ("The drift contributed to fading.", "The drift was responsible for fading.", "Words of cause: 0 -> 1")):
            self.differs(source, revised, expected)
        self.same("The room dried because of the heating.", "The room dried due to the heating.")
        self.same("It closed due to the fact that the heating failed.", "It closed because the heating failed.")

    def test_korean_source(self):
        self.same("2022년 3월부터 진열장 186개를 10분 간격으로 4년 동안 조사하였다(김하늘 등, 2020). 허용 범위는 5%p이고 유물은 3만 점이다.",
                  "From March 2022, we surveyed 186 display cases every 10 min for four years (Kim et al., 2020). "
                  "The tolerance was 5 percentage points, and there were 30,000 objects.")
        self.differs("일교차가 17.2%(32개)였다.", "The daily range was 17.2% (23 cases).", "32", "23")

    def test_command_line(self):
        a = self.path("a.md", "The loggers failed in 14 cases.\n\n## 7. References\n\nHart, 2021, pp. 3-9.\n")
        b = self.path("b.md", "The loggers failed in 14 of the cases.\n")
        c = self.path("c.md", "The loggers failed in 41 cases.\n")
        self.assertEqual(self.run_script("compare_facts.py", a, b).returncode, 0)
        self.assertEqual(self.run_script("compare_facts.py", a, c).returncode, 1)


if __name__ == "__main__":
    unittest.main()
