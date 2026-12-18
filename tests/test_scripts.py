"""Regression tests for scripts/gate.py and the documents that describe the package.

Run from the repository root:
  python3 -m unittest discover -s tests
Standard library only. Tests marked R8-n / R9-n reproduce a blocking defect from an earlier
review round and show it is now impossible, or outside what the script claims and said so in
the documents.
"""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EN = ROOT / "skills" / "atelier"
KO = ROOT / "skills" / "atelier-ko"
GATE = EN / "scripts" / "gate.py"
SAMPLE = ROOT / "examples" / "sample-scores.json"
VERSION = "0.9.4"


def run(script, *args, cwd=None):
    return subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", str(script), *map(str, args)],
                          capture_output=True, text=True, encoding="utf-8", cwd=cwd)


def load(path):
    import importlib.util
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location(path.stem + "_under_test", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sample():
    return json.loads(SAMPLE.read_text(encoding="utf-8"))


def passing():
    data = sample()
    for s in data["scorers"]:
        s["scores"] = {"goal": 8, "accuracy": 8, "feasibility": 8, "usability": 8, "risk": 8}
        s["task_scores"] = {"clarity-of-offer": 8, "brand-fit": 8}
    return data


def copy(data):
    return json.loads(json.dumps(data))


def read(path):
    return path.read_text(encoding="utf-8")


def flat(text):
    """One line, single spaces, lower case: for wording checks in wrapped docstrings."""
    return " ".join(text.split()).lower()


class GateCase(unittest.TestCase):
    def gate(self, data, raw=None):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "scores.json"
            p.write_text(raw if raw is not None else json.dumps(data, ensure_ascii=False), encoding="utf-8")
            r = run(GATE, p)
        out = r.stdout + r.stderr
        self.assertNotIn("Traceback", out)
        return r.returncode, out

    def code(self, data, expected, text=None):
        code, out = self.gate(data)
        self.assertEqual(code, expected, out)
        if text:
            self.assertIn(text, out)
        return out


class GateArithmeticTests(GateCase):
    def test_sample_fails_on_task_score(self):
        out = self.code(sample(), 1, "task weighted 7.80 < 8")
        self.assertIn("lowest common: 8.02, lowest task: 7.80", out)

    def test_passing_file_passes(self):
        self.code(passing(), 0, "PASS")

    def test_exact_eight_passes(self):
        data = passing()
        data["task_weights"] = {"a": 30, "b": 30, "c": 40}
        for s in data["scorers"]:
            s["task_scores"] = {"a": 7.3, "b": 8.7, "c": 8}
        self.code(data, 0)

    def test_near_miss_total_fails_and_never_prints_eight(self):
        data = passing()
        data["scorers"][1]["scores"]["goal"] = 7.9999999999
        out = self.code(data, 1, "common weighted")
        self.assertNotIn("lowest common: 8.00", out)

    def test_near_miss_item_fails(self):
        data = passing()
        data["scorers"][0]["scores"]["goal"] = 9
        data["scorers"][0]["scores"]["risk"] = 6.9999999995
        self.code(data, 1, "item 'risk'")

    def test_lowest_scorer_not_average(self):
        data = passing()
        data["scorers"][0]["scores"] = {k: 10 for k in data["scorers"][0]["scores"]}
        data["scorers"][1]["task_scores"]["brand-fit"] = 7.5
        self.code(data, 1, "scorer 2 (google): task weighted 7.80 < 8")

    def test_failed_or_missing_gate_fails(self):
        data = passing()
        data["scorers"][0]["gates"]["within-scope"] = "fail"
        self.code(data, 1, "gate 'within-scope' = fail")
        data = passing()
        del data["scorers"][1]["gates"]["within-scope"]
        self.code(data, 1, "gate 'within-scope' not reported")

    def test_blocking_defect_fails(self):
        data = passing()
        data["scorers"][0]["blocking_defects"] = [{"defect": "claims a price", "fix": "remove it"}]
        self.code(data, 1, "1 blocking defect(s)")

    def test_scorer_own_total_is_recomputed(self):
        data = passing()
        data["scorers"][0]["weighted"] = 9.5
        self.code(data, 0, "differs from the recomputed 8.00")

    def test_output_says_what_is_not_checked(self):
        out = self.code(passing(), 0)
        self.assertIn("which company makes each model, whether each score was blind", out)
        self.assertIn("whether each out note and company note is true", out)
        self.assertIn("whether a family left off the roster really cannot do the job", out)

    def test_weight_sum_error_is_a_plain_decimal(self):
        # A weight with many digits used to print the sum in exponent form (1E+2).
        data = passing()
        data["task_weights"] = {"clarity-of-offer": 50, "brand-fit": "WEIGHT"}
        long_weight = "50." + "0" * 90 + "1"
        raw = json.dumps(data).replace('"WEIGHT"', long_weight)
        code, out = self.gate(None, raw=raw)
        self.assertEqual(code, 2, out)
        self.assertIn("must sum to exactly 100 (got 100." + "0" * 90 + "1)", out)
        self.assertNotIn("E+", out)
        gate = load(GATE)
        from fractions import Fraction
        self.assertEqual(gate.show(Fraction(100) + Fraction(1, 10**95)), "100." + "0" * 94 + "1")
        self.assertEqual(gate.show(Fraction(100)), "100.00")


class GateStructureTests(GateCase):
    def test_bad_input_exits_2(self):
        cases = [
            ("tier", "M"), ("tier", "l"),
            ("weights", {"goal": 30, "accuracy": 20, "feasibility": 20, "usability": 15, "risk": 15}),
            ("task_weights", {"a": 50, "b": 40}), ("task_weights", {"a": 25, "b": 25, "c": 25, "d": 25}),
            ("task_weights", {"goal": 100}), ("task_weights", {"a": 0, "b": 100}),
            ("required_gates", []), ("required_gates", ["g1", "g1"]), ("scorers", {}),
        ]
        for key, value in cases:
            data = passing()
            data[key] = value
            self.code(data, 2)

    def test_scores_must_be_numbers_in_range(self):
        for bad in (11, -1, "8", True, None, 1e400):
            data = passing()
            data["scorers"][0]["scores"]["goal"] = bad
            self.code(data, 2)

    def test_unknown_or_missing_fields_refused(self):
        data = passing()
        data["scorers"][0]["blocking_defect"] = []
        self.code(data, 2, "unknown field")
        data = passing()
        data["Scorers"] = []
        self.code(data, 2, "unknown field")
        data = passing()
        del data["scorers"][0]["blocking_defects"]
        self.code(data, 2, "missing field")

    def test_gate_values_and_names_exact(self):
        for value in ("PASS", "ok", True, " pass"):
            data = passing()
            data["scorers"][0]["gates"]["within-scope"] = value
            self.code(data, 2)
        data = passing()
        data["scorers"][0]["gates"]["my-own-gate"] = "fail"
        self.code(data, 2, "not in required_gates")

    def test_duplicate_keys_exit_2(self):
        raw = json.dumps(passing()).replace('"tier": "L"', '"tier": "L", "tier": "L"')
        code, out = self.gate(None, raw=raw)
        self.assertEqual(code, 2)
        self.assertIn("duplicate key", out)

    def test_bom_is_accepted(self):
        code, _ = self.gate(None, raw="\ufeff" + json.dumps(passing()))
        self.assertEqual(code, 0)

    def test_odd_input_never_crashes(self):
        for raw in ('{"tier": "L", "candidate": "\\ud800"}', "[" * 5000, "NaN", "{}", "[]", "",
                    '{"tier": "L", "scores": 1' + "0" * 40 + "}"):
            code, _ = self.gate(None, raw=raw)
            self.assertEqual(code, 2, raw[:30])

    def test_old_format_refused_with_pointer(self):
        data = passing()
        data["subscribed_families"] = ["anthropic", "openai", "google"]
        self.code(data, 2, "0.5 format")
        data = passing()
        data["fallback"] = {"missing_family": "google"}
        self.code(data, 2, "0.5 format")

    def test_candidate_must_match(self):
        data = passing()
        data["scorers"][1]["candidate"] = "merge-v0"
        self.code(data, 2, "candidate must be 'merge-v1'")

    def test_defect_entries_checked(self):
        for bad in ([""], ["  "], [{"defect": "x", "fix": 3}], [{"defect": "x", "note": "y"}], [{}], [3], "x"):
            data = passing()
            data["scorers"][0]["blocking_defects"] = bad
            self.code(data, 2)


class GateNameTests(GateCase):
    """R8-4 and R9-3: invisible, combining, filler, full-width and look-alike characters in names."""
    BAD = ["goal\u034f", "g1\ufe0f", "\u200b", "g1\u200b", "\u3164", "ｇ1", "G1", "g 1", "g1\n", "", "-g1",
           "g\u0301", "g_1", "a" * 41, "gö"]

    def test_bad_names_refused_everywhere(self):
        for bad in self.BAD:
            data = passing()
            data["candidate"] = bad
            for s in data["scorers"]:
                s["candidate"] = bad
            self.code(data, 2, None)
            data = passing()
            data["required_gates"].append(bad)
            self.code(data, 2, None)
            data = passing()
            data["task_weights"] = {"clarity-of-offer": 60, bad: 40}
            for s in data["scorers"]:
                s["task_scores"] = {"clarity-of-offer": 8, bad: 8}
            self.code(data, 2, None)
            data = passing()
            data["roster"][1]["family"] = bad
            self.code(data, 2, None)

    def test_r9_3_reported_examples(self):
        data = passing()
        data["task_weights"] = {"goal\u034f": 100}
        for s in data["scorers"]:
            s["task_scores"] = {"goal\u034f": 9}
        self.code(data, 2, "must be 1-40 characters")
        data = passing()
        data["required_gates"] = ["g1", "g1\ufe0f"]
        self.code(data, 2, "must be 1-40 characters")

    def test_name_rule_is_ascii_only_in_code(self):
        gate = load(GATE)
        self.assertEqual(gate.NAME.pattern, r"[a-z0-9][a-z0-9-]{0,39}")
        for ch in map(chr, range(0x80, 0x3000)):
            self.assertIsNone(gate.NAME.fullmatch("g" + ch))


class GateRosterTests(GateCase):
    def test_missing_scorer_fails(self):
        data = passing()
        data["scorers"] = data["scorers"][:1]
        self.code(data, 1, "scorer family 'google' has no blind score")

    def test_out_family_passes_with_cause_and_check(self):
        data = passing()
        data["scorers"] = data["scorers"][:1]
        data["roster"][2] = {"family": "google", "role": "out", "cause": "quota",
                             "checked": "usage limit message seen at 14:05"}
        out = self.code(data, 0, "single-family scoring")
        self.assertIn("out: google (usage used up; checked: usage limit message seen at 14:05)", out)

    def test_out_rules(self):
        bad = [
            {"family": "google", "role": "out", "cause": "quota"},
            {"family": "google", "role": "out", "cause": "not-invited", "checked": "decided not to ask"},
            {"family": "google", "role": "out", "cause": "low-score", "checked": "scored too low"},
            {"family": "google", "role": "out", "cause": ["quota"], "checked": "limit message seen"},
            {"family": "google", "role": "out", "cause": "quota", "checked": "\u200b\u200b\u200b"},
            {"family": "google", "role": "out", "cause": "quota", "checked": "\u3164\u3164\u3164"},
            {"family": "google", "role": "out", "cause": "quota", "checked": "line one\nline two"},
            {"family": "google", "role": "out", "cause": "quota", "checked": "ok"},
            {"family": "google", "role": "out", "cause": "quota", "checked": "limit seen", "reason": "x"},
            {"family": "google", "role": "scorer", "cause": "quota"},
            {"family": "google", "role": "reviewer"},
        ]
        for entry in bad:
            data = passing()
            data["scorers"] = data["scorers"][:1]
            data["roster"][2] = entry
            self.code(data, 2)

    def test_b4_out_note_truth_is_the_chairs_check(self):
        # The script cannot read the free-text note: a known cause with a note that says
        # "not invited" passes. The docs and the output must say that judging the note is the chair's check.
        data = passing()
        data["scorers"] = data["scorers"][:1]
        data["roster"][2] = {"family": "google", "role": "out", "cause": "quota", "checked": "not invited"}
        out = self.code(data, 0)
        self.assertIn("whether each out note and company note is true", out)
        data["roster"][2]["cause"] = "not-invited"
        self.code(data, 2, "any other cause value is refused")
        self.assertIn("whether each out note and company note is true", flat(load(GATE).__doc__))
        for path in (EN / "SKILL.md", EN / "references" / "scorecard.md", ROOT / "README.md"):
            text = read(path)
            self.assertIn("whether each out note and company note is true", flat(text), path)
            self.assertNotIn("Any other reason (not invited, a low score) is refused", text, path)
        for path in (KO / "SKILL.md", KO / "references" / "scorecard.md", ROOT / "README.ko.md"):
            text = read(path)
            self.assertIn("빠진 회사의 메모와 회사 확인 메모가 사실인지", text, path)
            self.assertNotIn("다른 이유(부르지 않음, 낮은 점수)는 받지 않는다", text, path)

    def test_b2_roster_holds_families_that_can_score_and_docs_agree(self):
        # The first principle lets a family be left out because it cannot do this kind of job. The roster
        # holds only families with a model able to read and score the item; the reason for any family left
        # off is in the run log. No fourth out cause exists.
        gate = load(GATE)
        self.assertEqual(set(gate.CAUSES), {"quota", "subscription-ended", "connection-failed"})
        self.assertIn("able to read and score this kind", flat(gate.__doc__))
        self.assertIn("whether a family left off the roster really cannot do the job", flat(gate.__doc__))
        for path in (EN / "SKILL.md", EN / "references" / "scorecard.md", EN / "references" / "criteria-meeting.md"):
            self.assertIn("able to read and score this kind of item", read(path), path)
        for path in (EN / "SKILL.md", EN / "references" / "scorecard.md", ROOT / "README.md"):
            self.assertIn("whether a family left off the roster really cannot do the job", flat(read(path)), path)
        for path in (KO / "SKILL.md", KO / "references" / "scorecard.md", KO / "references" / "criteria-meeting.md"):
            self.assertIn("이런 항목을 읽고 채점할 수 있는 모델", read(path), path)
        for path in (KO / "SKILL.md", KO / "references" / "scorecard.md", ROOT / "README.ko.md"):
            self.assertIn("명단에서 뺀 회사가 정말 그 일을 못 하는지", read(path), path)

    def test_out_family_that_scored_is_refused(self):
        data = passing()
        data["roster"][2] = {"family": "google", "role": "out", "cause": "quota", "checked": "limit message seen"}
        self.code(data, 2, "not out for it")

    def test_exactly_one_maker_and_no_repeats(self):
        data = passing()
        data["roster"][1]["role"] = "maker"
        data["scorers"] = data["scorers"][1:]
        self.code(data, 2, "exactly one maker")
        data = passing()
        data["roster"][0]["role"] = "scorer"
        self.code(data, 2, "exactly one maker")
        data = passing()
        data["roster"].append({"family": "openai", "role": "scorer"})
        self.code(data, 2, "listed twice")

    def test_scorer_must_be_on_roster_and_not_maker(self):
        data = passing()
        data["scorers"][1]["family"] = "xai"
        self.code(data, 2, "not in the roster")
        data = passing()
        data["scorers"][0]["family"] = "anthropic"
        self.code(data, 2, "self-score")

    def test_one_family_cannot_pass(self):
        data = passing()
        data["roster"] = [{"family": "anthropic", "role": "maker"}]
        data["scorers"] = []
        self.code(data, 1, "reference draft")

    def test_two_family_subscriber_is_single_family(self):
        data = passing()
        data["roster"] = data["roster"][:2]
        data["scorers"] = data["scorers"][:1]
        self.code(data, 0, "single-family scoring")

    def test_fourth_family_counts(self):
        data = passing()
        data["roster"].append({"family": "xai", "role": "scorer"})
        self.code(data, 1, "scorer family 'xai' has no blind score")
        extra = copy(data["scorers"][0])
        extra["family"] = "xai"
        data["scorers"].append(extra)
        self.code(data, 0, "other families: 3")

    def test_r8_1_other_company_counts_like_any_family(self):
        data = passing()
        data["roster"] = [{"family": "anthropic", "role": "maker"},
                          {"family": "other-reka", "role": "scorer", "company_check": "vendor model card names its own lab"}]
        data["scorers"] = data["scorers"][:1]
        data["scorers"][0]["family"] = "other-reka"
        self.code(data, 0, "other-reka: company check: vendor model card names its own lab")
        data["roster"] = [{"family": "other-reka", "role": "maker", "company_check": "vendor model card names its own lab"},
                          {"family": "anthropic", "role": "scorer"}]
        data["scorers"][0]["family"] = "anthropic"
        self.code(data, 0)

    def test_other_company_needs_a_check_note(self):
        for entry in ({"family": "other-reka", "role": "scorer"},
                      {"family": "other-reka", "role": "scorer", "company_check": ""},
                      {"family": "other-reka", "role": "scorer", "company_check": "\u200b\u200b\u200b"},
                      {"family": "openai", "role": "scorer", "company_check": "\u200b\u200b\u200b"},
                      {"family": "openai", "role": "scorer", "company_check": "line one\nline two"}):
            data = passing()
            data["roster"][1] = entry
            data["scorers"][0]["family"] = entry["family"]
            self.code(data, 2)

    def test_listed_id_may_carry_a_company_check(self):
        # The criteria meeting records how the company was checked for every family, so a listed id
        # may carry the note too; the script prints it and judges nothing in it.
        data = passing()
        data["roster"][1]["company_check"] = "provider model page names the lab"
        self.code(data, 0, "openai: company check: provider model page names the lab")
        data["roster"][0]["company_check"] = "about screen of the tool"
        self.code(data, 0, "anthropic: company check: about screen of the tool")

    def test_ids_are_the_list_exactly_or_other(self):
        for bad in ("claude", "gpt", "codex", "gemini", "mistralai", "o5mini", "myo5min1", "myo5pr0", "r3k4",
                    "reka", "Anthropic", "open-ai", "other-", "other--x", "other-openai", "other-google"):
            data = passing()
            data["roster"][1]["family"] = bad
            data["scorers"][0]["family"] = bad
            self.code(data, 2)

    def test_r8_2_r9_1_lookalikes_are_a_chair_check_and_docs_say_so(self):
        # The script no longer judges spelling: an other-<slug> with a company check passes as written.
        # Telling two names for one company apart is the chair's roster check, and the documents say so.
        data = passing()
        data["roster"] = [{"family": "openai", "role": "maker"},
                          {"family": "other-myo5min1", "role": "scorer", "company_check": "lab named on model page"}]
        data["scorers"] = data["scorers"][:1]
        data["scorers"][0]["family"] = "other-myo5min1"
        out = self.code(data, 0)
        self.assertIn("other-myo5min1: company check: lab named on model page", out)
        self.assertIn("which company makes each model", out)
        gate = load(GATE)
        self.assertIn("cannot tell two names for one company apart", gate.__doc__)
        for path in (EN / "SKILL.md", EN / "references" / "scorecard.md"):
            self.assertIn("cannot tell two names for one company apart", read(path), path)
        for path in (KO / "SKILL.md", KO / "references" / "scorecard.md"):
            self.assertIn("한 회사의 두 이름을 구별하지 못한다", read(path), path)

    def test_no_fuzzy_matching_left_in_code(self):
        src = read(GATE)
        for gone in ("one_off", "looks_like", "DIGIT_LOOKS", "clash", "near(", "WORD_TO_COMPANY", "unicodedata"):
            self.assertNotIn(gone, src)


class GateVoidAndOpenDefectTests(GateCase):
    def test_r8_3_non_blind_score_is_not_entered(self):
        data = passing()
        data["scorers"][1]["blind"] = False
        self.code(data, 2, "only blind scores are entered")
        data["scorers"][1]["blind"] = "yes"
        self.code(data, 2, "only blind scores are entered")

    def test_void_family_must_still_score_blind(self):
        data = passing()
        data["scorers"] = data["scorers"][:1]
        data["void_scores"] = ["google"]
        self.code(data, 1, "has only a score that was not blind")

    def test_void_family_cannot_be_out_or_maker(self):
        data = passing()
        data["scorers"] = data["scorers"][:1]
        data["roster"][2] = {"family": "google", "role": "out", "cause": "quota", "checked": "limit message seen"}
        data["void_scores"] = ["google"]
        self.code(data, 2, "not out for it")
        data = passing()
        data["void_scores"] = ["anthropic"]
        self.code(data, 2, "self-score")
        data = passing()
        data["void_scores"] = ["google", "google"]
        self.code(data, 2, "listed twice")

    def test_r9_2_blind_then_void_needs_a_later_blind_check(self):
        # A passing blind entry exists; afterwards a non-blind score from the same family raised a blocker.
        data = passing()
        data["void_scores"] = ["google"]
        data["open_defects"] = [{"id": "od1", "from": "google", "source": "non-blind-score",
                                 "defect": "the offer states a delivery time the shop never confirmed",
                                 "fix": "remove the delivery time"}]
        self.code(data, 1, "open defect od1 (non-blind-score from google) has not been checked")
        # Only a blind scorer entry that answers od1 clears it.
        data["scorers"][1]["open_defects_checked"] = {"od1": "fixed"}
        self.code(data, 0, "open defect od1 (non-blind-score from google): fixed per google")

    def test_void_then_blind_passes(self):
        data = passing()
        data["void_scores"] = ["openai"]
        self.code(data, 0, "openai: a score that was not blind was set aside")

    def test_open_defect_shape(self):
        base = {"id": "od1", "from": "google", "source": "non-blind-score", "defect": "x"}
        bad = [dict(base, source="other"), dict(base, id="OD1"), dict(base, defect=""), dict(base, extra=1),
               dict(base, **{"from": "openai"}), dict(base, **{"from": "xai"}),
               {k: v for k, v in base.items() if k != "defect"}]
        for d in bad:
            data = passing()
            data["void_scores"] = ["google"]
            data["open_defects"] = [d]
            self.code(data, 2)
        data = passing()
        data["void_scores"] = ["google"]
        data["open_defects"] = [base, dict(base)]
        self.code(data, 2, "used twice")

    def test_same_family_review_defect_needs_other_family_check(self):
        data = passing()
        data["open_defects"] = [{"id": "sf1", "from": "anthropic", "source": "same-family-review",
                                 "defect": "the call to action links nowhere", "fix": "link the order page"}]
        self.code(data, 1, "open defect sf1 (same-family-review from anthropic)")
        data["scorers"][0]["open_defects_checked"] = {"sf1": "refuted"}
        self.code(data, 0, "refuted per openai")
        data["open_defects"][0]["from"] = "openai"
        self.code(data, 2, "comes from the maker's family")

    def test_open_defect_checks_are_exact(self):
        data = passing()
        data["open_defects"] = [{"id": "sf1", "from": "anthropic", "source": "same-family-review", "defect": "x"}]
        for checked in ({"sf1": "ok"}, {"sf1": "present"}, {"sf2": "fixed"}, ["sf1"]):
            data["scorers"][0]["open_defects_checked"] = checked
            self.code(data, 2)

    def test_duplicate_entry_from_one_family_refused(self):
        data = passing()
        data["scorers"].append(copy(data["scorers"][1]))
        self.code(data, 2, "a second entry")


class GateRescoreTests(GateCase):
    def gap_file(self):
        data = passing()
        data["scorers"][0]["scores"] = {k: 10 for k in data["scorers"][0]["scores"]}
        data["scorers"][0]["task_scores"] = {"clarity-of-offer": 10, "brand-fit": 10}
        data["scorers"][1]["scores"] = {k: 7 for k in data["scorers"][1]["scores"]}
        return data

    def rescore(self, data, family_index):
        r = copy(data["scorers"][family_index])
        r["rescore"] = True
        r["scores"] = {k: 8.5 for k in r["scores"]}
        r["task_scores"] = {"clarity-of-offer": 8.5, "brand-fit": 8.5}
        data["scorers"].append(r)
        return data

    def test_gap_without_rescore_fails_with_note(self):
        self.code(self.gap_file(), 1, "differ by more than 2")

    def test_allowed_rescore_counts(self):
        data = self.rescore(self.gap_file(), 1)
        data["deciding_check"] = "ran the hero copy past the brand voice list with both scorers"
        out = self.code(data, 0, "replaced by the allowed rescore")
        self.assertIn("lowest common: 8.50", out)

    def test_b5_one_side_rescore_and_dropped_defect_note(self):
        # Either or both of the two families may rescore once; the script accepts one side alone.
        data = self.gap_file()
        data["scorers"][1]["blocking_defects"] = [{"defect": "the price table omits tax", "fix": "add tax"}]
        data = self.rescore(data, 1)
        data["scorers"][-1]["blocking_defects"] = []
        data["deciding_check"] = "checked the price table against the brief with both scorers"
        out = self.code(data, 0, "replaced by the allowed rescore")
        self.assertIn("the rescore no longer lists 1 blocking defect(s)", out)
        self.assertIn("the price table omits tax", out)
        # A rescore that keeps the defect fails and prints no such note.
        data["scorers"][-1]["blocking_defects"] = [{"defect": "the price table omits tax", "fix": "add tax"}]
        out = self.code(data, 1, "1 blocking defect(s)")
        self.assertNotIn("no longer lists", out)
        for path in (EN / "SKILL.md", EN / "references" / "scorecard.md"):
            text = read(path)
            self.assertIn("either or both of the two families may rescore once", text, path)
            self.assertNotIn("let both rescore once", text, path)
        for path in (KO / "SKILL.md", KO / "references" / "scorecard.md"):
            text = read(path)
            self.assertIn("두 회사 중 한쪽이나 양쪽이 한 번 다시 채점할 수 있다", text, path)
            self.assertNotIn("둘 다 한 번 다시 채점한다", text, path)

    def test_rescore_rules(self):
        data = self.rescore(self.gap_file(), 1)
        self.code(data, 2, "deciding_check is required")
        no_gap = self.rescore(passing(), 1)
        no_gap["deciding_check"] = "ran a deciding check"
        self.code(no_gap, 2, "allowed only when")
        alone = self.gap_file()
        alone["scorers"][1]["rescore"] = True
        alone["deciding_check"] = "ran a deciding check"
        self.code(alone, 2, "needs the family's first blind entry")
        twice = self.rescore(self.rescore(self.gap_file(), 1), 1)
        twice["deciding_check"] = "ran a deciding check"
        self.code(twice, 2, "a second rescore")
        stray = passing()
        stray["deciding_check"] = "ran a deciding check"
        self.code(stray, 2, "only for the one allowed rescore")
        false_flag = passing()
        false_flag["scorers"][0]["rescore"] = False
        self.code(false_flag, 2, "either true or left out")


class R10Tests(GateCase):
    """Round 10 blocking defects (R10-n), each shown impossible now."""

    def three(self, totals):
        data = passing()
        data["roster"].append({"family": "xai", "role": "scorer"})
        data["scorers"].append(copy(data["scorers"][0]))
        data["scorers"][-1]["family"] = "xai"
        for s, t in zip(data["scorers"], totals):
            s["scores"] = {k: t for k in s["scores"]}
            s["task_scores"] = {k: t for k in s["task_scores"]}
        return data

    def add_rescore(self, data, index, value=8):
        r = copy(data["scorers"][index])
        r["rescore"] = True
        r["scores"] = {k: value for k in r["scores"]}
        r["task_scores"] = {k: value for k in r["task_scores"]}
        data["scorers"].append(r)
        data["deciding_check"] = "ran one deciding check"
        return data

    def test_r10_2_rescores_belong_to_one_disagreeing_pair(self):
        # 7, 7 and 10: the two 7s do not disagree with each other, so they cannot both rescore.
        both_low = self.add_rescore(self.add_rescore(self.three([7, 7, 10]), 0), 1)
        self.code(both_low, 2, "do not differ by more than 2")
        # One 7 and the 10 are the disagreeing pair: either or both of them may rescore.
        pair = self.add_rescore(self.add_rescore(self.three([7, 10, 10]), 0), 1, 9)
        code, out = self.gate(pair)
        self.assertNotEqual(code, 2, out)
        one = self.add_rescore(self.three([7, 7, 10]), 0)
        code, out = self.gate(one)
        self.assertNotEqual(code, 2, out)
        # Three rescores are never one pair.
        all3 = self.add_rescore(self.add_rescore(self.add_rescore(self.three([7, 7, 10]), 0), 1), 2, 9)
        self.code(all3, 2, "3 families rescored")
        for path in (EN / "references" / "scorecard.md", GATE):
            self.assertIn("more than 2", read(path))
        self.assertIn("the two 7s cannot both rescore", read(EN / "references" / "scorecard.md"))
        self.assertIn("7점 둘은 함께 다시 채점할 수 없다", read(KO / "references" / "scorecard.md"))


class DocTests(unittest.TestCase):
    """Wording and privacy checks kept from rounds 10 and 11."""

    def test_r10_1_no_personal_names_in_package(self):
        # Any user folder written with a name fails, in any script and with single or doubled
        # backslashes; placeholders start with "<". The folder words are built from pieces so
        # this test cannot match itself.
        home, users = "ho" + "me", "us" + "ers"
        user_folder = re.compile(r"(?:/" + home + r"/|/" + users + r"/|\b[a-z]:\\{1,2}" + users
                                 + r"\\{1,2})[^<\s\"'/\\)`]", re.IGNORECASE)
        for bad in ("/" + home + "/x", "/U" + users[1:] + "/\u00c9", "C:\\U" + users[1:] + "\\x",
                    "C:\\\\U" + users[1:] + "\\\\x", "/" + home + "/\uc601"):
            self.assertIsNotNone(user_folder.search(bad), bad)
        self.assertIsNone(user_folder.search("/" + home + "/<you>/x"))
        for path in ROOT.rglob("*"):
            if path.is_file() and "__pycache__" not in path.parts:
                try:
                    text = path.read_text(encoding="utf-8")
                except UnicodeDecodeError:
                    continue
                self.assertIsNone(user_folder.search(text), path)
        # The credit is one name in three files: the OWNER_NAME template, or the name the README
        # tells the user to put in its place (round 18: the test must not refuse that edit).
        plugin = json.loads(read(ROOT / ".claude-plugin" / "plugin.json"))
        market = json.loads(read(ROOT / ".claude-plugin" / "marketplace.json"))
        name = plugin["author"]["name"]
        self.assertTrue(name.strip())
        self.assertEqual(market["owner"]["name"], name)
        self.assertIn(name, read(ROOT / "LICENSE"))
        if name != "OWNER_NAME":
            for rel in (".claude-plugin/plugin.json", ".claude-plugin/marketplace.json", "LICENSE"):
                self.assertNotIn("OWNER_NAME", read(ROOT / rel), rel)

    def test_r10_6_proposal_carries_no_model_names(self):
        en, ko = read(EN / "SKILL.md"), read(KO / "SKILL.md")
        en_line = [l for l in en.splitlines() if l.startswith("- **L proposal**")][0]
        ko_line = [l for l in ko.splitlines() if l.startswith("- **L 제안**")][0]
        self.assertNotIn("the run-log line", en_line)
        self.assertIn("families", en_line)
        self.assertNotIn("실행 기록 한 줄", ko_line)
        self.assertIn("회사", ko_line)

    def test_r11_4_fallback_table_comes_first(self):
        for path, first, gap in ((EN / "references" / "fallbacks.md", "Use the table first",
                                  "only when the table leaves it open"),
                                 (KO / "references" / "fallbacks.md", "표를 먼저 따른다",
                                  "표가 비워 두는 역할")):
            text = read(path)
            self.assertIn(first, text, path)
            self.assertIn(gap, text, path)
            self.assertNotIn("any other family in the step 0 inventory that can do the job takes", text)
        # The table never stops a roster family from scoring.
        self.assertIn("Scoring is not decided by this table", read(EN / "references" / "fallbacks.md"))
        self.assertIn("채점은 이 표로 정하지 않는다", read(KO / "references" / "fallbacks.md"))
        self.assertIn("Every other roster family still scores", read(EN / "SKILL.md"))
        self.assertIn("명단의 나머지 회사는 그래도 모두 채점한다", read(KO / "SKILL.md"))


class R15Tests(unittest.TestCase):
    """Round 15 and 0.9.0: no blinding script; the chair reads with a checklist; write isolation or stop."""

    def test_blind_script_is_gone(self):
        for folder in (EN, KO):
            self.assertFalse((folder / "scripts" / ("blind" + ".py")).exists(), folder)
            self.assertEqual(sorted(p.name for p in (folder / "scripts").iterdir()), ["gate.py"], folder)

    def test_no_document_but_the_changelog_names_it(self):
        for path in ROOT.rglob("*"):
            if path.is_file() and path.suffix in (".md", ".json", ".py") and path.name != "CHANGELOG.md" \
                    and path != Path(__file__).resolve():
                self.assertNotIn("blind" + ".py", read(path), path)

    def test_checklist_exists_and_is_used(self):
        for folder, words in ((EN, ("Blinding is the chair's own reading", "Hidden characters", "link count of 1",
                                    "cmp A.md B.md", "every copy read before sending: yes")),
                              (KO, ("가리기는 의장이 직접 읽는 일", "보이지 않는 문자", "링크 수가 1",
                                    "cmp A.md B.md", "보내기 전에 모든 복사본을 읽었음: 예"))):
            text = read(folder / "references" / "blinding-checklist.md")
            for w in words:
                self.assertIn(w, text, (folder, w))
            for path in (folder / "SKILL.md", folder / "references" / "cli-recipes.md", folder / "assets" / "run-log.md"):
                self.assertIn("references/blinding-checklist.md", read(path), path)
        self.assertIn("no script does it", read(EN / "SKILL.md"))
        self.assertIn("스크립트에 맡기지 않는다", read(KO / "SKILL.md"))

    def test_a1_no_write_isolation_means_no_run(self):
        en, ko = read(EN / "SKILL.md"), read(KO / "SKILL.md")
        self.assertIn("If a tool has no mode that blocks writes, do not run it on files", en)
        self.assertIn("If neither is possible, do not run that family. It is not out: leave it off the roster", en)
        self.assertIn("쓰기를 막는 모드가 없는 도구는 파일 위에서 돌리지 않는다", ko)
        self.assertIn("둘 다 안 되면 그 회사는 돌리지 않는다", ko)
        for text in (en, ko, read(EN / "references" / "cli-recipes.md"), read(KO / "references" / "cli-recipes.md")):
            self.assertNotIn("git status", text)
        self.assertNotIn("otherwise run them in an empty folder", en)
        self.assertNotIn("없으면 채점 묶음만 넣은 빈 폴더에서 돌린다", ko)

    def test_prereview_isolation_is_consistent(self):
        for path in (EN / "references" / "cli-recipes.md", EN / "SKILL.md"):
            self.assertNotIn("check after the run that nothing outside the folder changed", read(path), path)
        for path in (KO / "references" / "cli-recipes.md", KO / "SKILL.md"):
            self.assertNotIn("폴더 밖이 바뀌지 않았는지 확인", read(path), path)
        for path in (EN / "SKILL.md", EN / "references" / "fallbacks.md"):
            self.assertIn("write isolation unavailable", read(path), path)
        for path in (KO / "SKILL.md", KO / "references" / "fallbacks.md"):
            self.assertIn("쓰기 분리 불가", read(path), path)
        self.assertIn("cannot be run with write isolation", read(EN / "references" / "scorecard.md"))
        self.assertIn("쓰기를 막고 돌릴 수 없는 회사", read(KO / "references" / "scorecard.md"))
        self.assertNotIn("Prefer a planning", read(EN / "references" / "cli-recipes.md"))
        self.assertIn("do not create, change or delete any file", read(EN / "assets" / "scorer-prompt.md"))
        self.assertIn("파일을 만들거나 바꾸거나 지우지 마라", read(KO / "assets" / "scorer-prompt.md"))

    def test_prereview_checklist_details(self):
        for folder in (EN, KO):
            text = read(folder / "references" / "blinding-checklist.md")
            self.assertIn(r"\p{M}", text)
            self.assertIn(r"[^\P{C}\t\r\n]", text)
            self.assertIn("--strip-trailing-cr", text)
            self.assertIn("--strip-trailing-cr", read(folder / "references" / "cli-recipes.md"))
        self.assertIn("No output does not prove the file is clean", read(EN / "references" / "blinding-checklist.md"))
        self.assertIn("깨끗하다는 증명은 아니다", read(KO / "references" / "blinding-checklist.md"))
        self.assertNotIn("map.json", read(ROOT / ".gitignore"))

    def test_copies_are_plain_files_and_checked(self):
        en, ko = read(EN / "references" / "cli-recipes.md"), read(KO / "references" / "cli-recipes.md")
        self.assertIn("never `ln`", en)
        self.assertIn("link count of 1", en)
        self.assertIn("`ln`, 바로가기, 심볼릭 링크는 쓰지 않는다", ko)
        self.assertIn("링크 수가 1", ko)
        self.assertIn("cmp <packet>/A.md <packet>/B.md", en)
        self.assertIn("cmp <꾸러미>/A.md <꾸러미>/B.md", ko)
        self.assertIn("diff -u cand_x.md <packet>/A.md", en)
        self.assertIn("diff -u cand_x.md <꾸러미>/A.md", ko)
        self.assertIn("outside every packet folder", en)
        self.assertIn("어느 꾸러미 폴더에도 두지 않는다", ko)
        for text in (en, read(EN / "SKILL.md")):
            self.assertIn("stops writes, not reads", text)
        for text in (ko, read(KO / "SKILL.md")):
            self.assertIn("쓰기만 막고 읽기는 막지 않", text)

    def test_r15_readme_notes(self):
        for path in (ROOT / "README.md", ROOT / "README.ko.md"):
            text = read(path)
            self.assertIn("0.9.0", text, path)
            self.assertNotIn("this package, 0.8.0", text, path)
            self.assertNotIn("이 패키지 0.8.0", text, path)
            install = [s for s in text.split("\n## ") if s.startswith(("Install\n", "설치\n"))][0]
            self.assertIn(".agents/skills/", install, path)
            self.assertIn("blinding-checklist", text, path)
        self.assertIn("much harder, not impossible", read(ROOT / "README.md"))
        self.assertIn("불가능하지는 않다", read(ROOT / "README.ko.md"))

    def test_kept_round_14_notes(self):
        self.assertIn("*\"First list failure cases tests and checklists would miss, then design against them.\"*",
                      read(EN / "SKILL.md"))
        self.assertIn("First list failure cases tests and checklists would miss, then design against them.",
                      read(EN / "assets" / "brief-template.md"))
        self.assertIn("테스트와 체크리스트가 놓칠 실패 상황을 먼저 적고, 그것을 막도록 설계하라.",
                      read(KO / "assets" / "brief-template.md"))
        self.assertIn("in a counted entry, a gate missing", read(EN / "references" / "scorecard.md"))
        self.assertIn("세는 항목에 빠진 관문은 탈락", read(KO / "references" / "scorecard.md"))
        self.assertIn("check each copy against its source", read(EN / "SKILL.md"))
        self.assertIn("복사본마다 원본과 비교", read(KO / "SKILL.md"))


class R13NoteTests(unittest.TestCase):
    """Round 13: the docs describe copying by hand."""

    def test_docs_describe_copying_by_hand(self):
        for path in (EN / "SKILL.md", EN / "references" / "cli-recipes.md", ROOT / "README.md",
                     ROOT / "examples" / "worked-example.md"):
            text = read(path)
            self.assertIn("by hand", text, path)
            for gone in ("--out", "--map", "--scan", "keeps the map", "keeps the mapping"):
                self.assertNotIn(gone, text, (path, gone))
        for path in (KO / "SKILL.md", KO / "references" / "cli-recipes.md", ROOT / "README.ko.md"):
            text = read(path)
            self.assertIn("손", text, path)
            for gone in ("--out", "--map", "--scan", "대응표를 따로"):
                self.assertNotIn(gone, text, (path, gone))
        self.assertIn("private note outside that folder", read(EN / "references" / "cli-recipes.md"))
        self.assertIn("폴더 밖의 비공개 메모", read(KO / "references" / "cli-recipes.md"))

    def test_readme_promise_matches_the_tiers(self):
        self.assertIn("important work reaches you only after", read(ROOT / "README.md"))
        self.assertIn("quick jobs (S) use one model", read(ROOT / "README.md"))
        self.assertIn("중요한 일(L)은 관문을 넘기 전에는", read(ROOT / "README.ko.md"))
        self.assertNotIn("you only see work that every other model scores", read(ROOT / "README.md"))

    def test_kept_first_scores_note_goes_to_the_run_log(self):
        self.assertIn("leave `deciding_check` out of the scores file", read(EN / "references" / "scorecard.md"))
        self.assertIn("`deciding_check`를 적지 않고", read(KO / "references" / "scorecard.md"))

    def test_step_0_item_1_is_split_into_points(self):
        self.assertIn("   - **List.**", read(EN / "SKILL.md"))
        self.assertIn("   - **꼽기.**", read(KO / "SKILL.md"))


class R12NoteTests(GateCase):
    """Round 12 notes."""

    def test_text_fields_take_text_or_a_list_of_text(self):
        data = passing()
        data["scorers"][0]["strength"] = ["clear steps", "honest limits"]
        code, out = self.gate(data)
        self.assertNotEqual(code, 2, out)
        data["scorers"][0]["strength"] = ["clear steps", 7]
        self.code(data, 2, "must be text or a list of text lines")

    def test_docs_match_what_was_checked(self):
        for path in (EN / "SKILL.md", EN / "references" / "scorecard.md"):
            self.assertIn("Offer the rescore to both families of that pair", read(path), path)
        for path in (KO / "SKILL.md", KO / "references" / "scorecard.md"):
            self.assertIn("재채점 기회는 그 두 회사 모두에게 주고", read(path), path)
        self.assertIn("longer than 300 characters or shorter than three letters or digits",
                      read(EN / "references" / "scorecard.md"))
        self.assertIn("300자를 넘거나", read(KO / "references" / "scorecard.md"))
        self.assertNotIn("stray write touches nothing", read(EN / "references" / "cli-recipes.md"))
        self.assertIn("That folder is not a sandbox", read(EN / "references" / "cli-recipes.md"))
        self.assertIn("그 폴더는 샌드박스가 아니다", read(KO / "references" / "cli-recipes.md"))
        for path in (EN / "SKILL.md", EN / "references" / "case-studies.md"):
            self.assertNotIn("nearly 0.9", read(path), path)
        for path in (KO / "SKILL.md", KO / "references" / "case-studies.md"):
            self.assertNotIn("0.9점 가까이", read(path), path)
        self.assertIn("read from was not shown in their output [unverified]", read(ROOT / "README.md"))
        self.assertIn("어느 폴더에서 읽었는지는 출력에 나오지 않았다 [미확인]", read(ROOT / "README.ko.md"))
        self.assertIn("cmp $P/A.md $P/B.md", read(ROOT / "examples" / "worked-example.md"))


class R11NoteTests(GateCase):
    def test_huge_digit_score_is_an_input_error(self):
        data = passing()
        big = "7." + "0" * 5000 + "1"
        data["scorers"][0]["scores"]["goal"] = "BIG"
        code, out = self.gate(None, raw=json.dumps(data).replace('"BIG"', big))
        self.assertEqual(code, 2, out[:500])
        self.assertIn("too many digits", out)

    def test_readmes_name_tested_agents_and_byte_order_mark(self):
        for path, words in ((ROOT / "README.md", ("Codex CLI", "Antigravity CLI", "byte order mark")),
                            (ROOT / "README.ko.md", ("Codex CLI", "Antigravity CLI", "바이트 순서 표시"))):
            text = read(path)
            for w in words:
                self.assertIn(w, text, (path, w))
            self.assertNotIn("only tested discovery in Claude Code", text)
            self.assertNotIn("찾기 시험은 Claude Code에서만 했다", text)

    def test_labels_lowercase_rule_written(self):
        self.assertIn("lowercase", read(EN / "references" / "scorecard.md"))
        self.assertIn("소문자", read(KO / "references" / "scorecard.md"))


class PackageTests(unittest.TestCase):
    def frontmatter(self, path):
        text = read(path)
        self.assertTrue(text.startswith("---\n"))
        head, body = text[4:].split("\n---\n", 1)
        fields = dict(re.findall(r"^(name|description): (.*)$", head, re.M))
        version = re.search(r'version: "([^"]+)"', head).group(1)
        return fields, version, body

    def test_skill_files_valid_and_in_sync(self):
        for folder in (EN, KO):
            fields, version, body = self.frontmatter(folder / "SKILL.md")
            self.assertEqual(fields["name"], folder.name)
            self.assertRegex(fields["name"], r"^[a-z0-9-]{1,64}$")
            self.assertTrue(0 < len(fields["description"]) <= 1024)
            self.assertLess(len(body.splitlines()), 500)
            self.assertEqual(version, VERSION)
        heads = [re.findall(r"^#{2,3} ", read(f / "SKILL.md"), re.M) for f in (EN, KO)]
        self.assertEqual(heads[0], heads[1])

    def test_versions_agree(self):
        plugin = json.loads(read(ROOT / ".claude-plugin" / "plugin.json"))
        self.assertEqual(plugin["version"], VERSION)
        self.assertTrue(read(ROOT / "CHANGELOG.md").split("\n## ")[1].startswith(VERSION))

    def test_scripts_identical_in_both_skills(self):
        for name in ("gate.py",):
            self.assertEqual((EN / "scripts" / name).read_bytes(), (KO / "scripts" / name).read_bytes(), name)

    def test_use_everything_principle_comes_first(self):
        en = read(EN / "SKILL.md").split("## Hard rules", 1)[1]
        ko = read(KO / "SKILL.md").split("## 늘 지키는 규칙", 1)[1]
        self.assertIn("every subscription", re.search(r"^- .*$", en, re.M).group(0))
        self.assertIn("모든 구독", re.search(r"^- .*$", ko, re.M).group(0))

    def test_docs_state_what_scripts_do_not_check(self):
        en = read(EN / "references" / "scorecard.md")
        ko = read(KO / "references" / "scorecard.md")
        for phrase in ("not entered", "other-<slug>", "company_check", "open_defects", "void_scores", "roster"):
            self.assertIn(phrase, en)
            self.assertIn(phrase, ko)
        self.assertIn("Blinding has no script", read(EN / "SKILL.md"))

    def test_fallback_label_is_identical_everywhere(self):
        labels = {EN: "Fallback run: <missing family>, <cause and what was checked>, <family that covered>",
                  KO: "대체 실행: <빠진 회사>, <원인과 확인한 것>, <대신 맡은 회사>"}
        for folder, label in labels.items():
            for path in (folder / "SKILL.md", folder / "references" / "fallbacks.md",
                         folder / "assets" / "run-log.md"):
                text = read(path)
                self.assertIn("`" + label + "`", text, path)
                self.assertNotIn("대신 맡은 모델", text, path)
                self.assertNotIn("covered by <who>", text, path)

    def test_no_old_format_in_docs(self):
        files = [p for p in ROOT.rglob("*") if p.is_file() and p.suffix in (".md", ".json")
                 and p.name != "CHANGELOG.md"]
        for p in files:
            text = read(p)
            for old in ("subscribed_families", "missing_families", "expected_scorer_families", "maker_families",
                        "--strict", '"blind": false'):
                self.assertNotIn(old, text, p)

    def test_sample_and_example_agree(self):
        ex = read(ROOT / "examples" / "worked-example.md")
        self.assertIn("lowest common: 8.02, lowest task: 7.80", ex)
        r = run(GATE, SAMPLE)
        self.assertEqual(r.returncode, 1)
        self.assertIn(r.stdout.splitlines()[0], ex)


class R16Tests(unittest.TestCase):
    """Round 16 and 0.9.1: untrusted output is shown escaped; identical copies are checked, not refused."""

    def checklist_pattern(self, folder):
        line = [l for l in read(folder / "references" / "blinding-checklist.md").splitlines() if "grep -naP '" in l][0]
        return re.search(r"grep -naP '(.*)' A\.md \| cat -v", line).group(1)

    def test_d1_wording(self):
        for folder in (EN, KO):
            text = read(folder / "references" / "blinding-checklist.md")
            for w in ("| cat -v`", r"\r(?!$)", r"\x{2800}", r"\x{00A0}", r"\x{202F}", "Git Bash", "^M", "^["):
                self.assertIn(w, text, (folder, w))
            self.assertIn("| cat -v", read(folder / "references" / "cli-recipes.md"))
        self.assertEqual(self.checklist_pattern(EN), self.checklist_pattern(KO))

    def test_d1_pipeline_shows_control_bytes_escaped(self):
        import os
        import shutil
        if not (shutil.which("grep") and shutil.which("cat") and shutil.which("diff")):
            self.skipTest("grep, cat or diff not found")
        env = dict(os.environ, LC_ALL="C.UTF-8")
        pattern = self.checklist_pattern(EN)

        probe = subprocess.run(["grep", "-qP", "a"], input=b"a\n", capture_output=True, env=env)
        if probe.returncode != 0:
            self.skipTest("grep -P not available: " + probe.stderr.decode(errors="replace"))

        def piped(path):
            # The pattern goes on standard input: a Windows program that starts Git Bash's grep
            # can strip backslashes and braces from an argument (round 17).
            first = subprocess.run(["grep", "-naP", "-f", "-", str(path)], input=(pattern + "\n").encode(),
                                   capture_output=True, env=env)
            self.assertIn(first.returncode, (0, 1), first.stderr.decode(errors="replace"))
            return subprocess.run(["cat", "-v"], input=first.stdout, capture_output=True, env=env).stdout

        with tempfile.TemporaryDirectory() as d:
            a, crlf, src = Path(d) / "A.md", Path(d) / "C.md", Path(d) / "src.md"
            a.write_bytes("clean line\nnote\rPASS\x1b[0m\nx\u202eabc\nbraille\u2800x\nnbsp\u00a0x\n"
                          "em\u2003x\nideo\u3000x\n".encode())
            crlf.write_bytes(b"one\r\ntwo\r\n")
            src.write_bytes(b"clean line\nnote PASS\n")
            out = piped(a)
            for bad in (b"\x1b", b"\r", "\u202e".encode()):
                self.assertNotIn(bad, out)
            listed = [line.split(b":", 1)[0] for line in out.splitlines()]
            self.assertEqual(listed, [b"2", b"3", b"4", b"5", b"6", b"7"])
            self.assertIn(b"^M", out)
            self.assertIn(b"^[", out)
            self.assertEqual(piped(crlf), b"")
            first = subprocess.run(["diff", "-u", str(src), str(a)], capture_output=True, env=env)
            self.assertEqual(first.returncode, 1)
            shown = subprocess.run(["cat", "-v"], input=first.stdout, capture_output=True, env=env).stdout
            self.assertNotIn(b"\x1b", shown)
            self.assertNotIn(b"\r", shown)
            self.assertIn(b"+note^MPASS^[[0m", shown)

    def test_d2_identical_copies_are_checked_not_refused(self):
        for path in (EN / "references" / "blinding-checklist.md", EN / "references" / "cli-recipes.md"):
            text = read(path)
            self.assertIn("became the same text after blinding", text, path)
            self.assertIn("keep both labels and go on", text, path)
            self.assertNotIn("must report a difference", text, path)
            self.assertNotIn("no two labels hold the same candidate", text, path)
        for path in (KO / "references" / "blinding-checklist.md", KO / "references" / "cli-recipes.md"):
            text = read(path)
            self.assertIn("가린 뒤 같은 글이 된", text, path)
            self.assertIn("두 글자를 그대로 두고 계속한다", text, path)
            self.assertNotIn("다르다고 알려 줘야", text, path)
            self.assertNotIn("두 글자에 같은 후보가 들어 있", text, path)
        self.assertNotIn("no two labels hold the same candidate", read(EN / "SKILL.md"))
        self.assertNotIn("두 글자에 같은 후보가 들어 있지 않은지", read(KO / "SKILL.md"))

    def test_r16_notes(self):
        for folder in (EN, KO):
            self.assertIn("tail -c 4 A.md | od -c", read(folder / "references" / "blinding-checklist.md"))
            self.assertNotIn("tail -c 2", read(folder / "references" / "blinding-checklist.md"))
        for path in (EN / "SKILL.md", EN / "references" / "cli-recipes.md"):
            self.assertNotIn("reviewed text", read(path), path)
            self.assertIn("the text under review", read(path), path)
        for path in (KO / "SKILL.md", KO / "references" / "cli-recipes.md"):
            self.assertNotIn("검토를 마친 글", read(path), path)
        for path in (EN / "SKILL.md", EN / "references" / "criteria-meeting.md"):
            self.assertNotIn("the scripts cannot", read(path).lower(), path)
        self.assertIn("or be run with write isolation", run(GATE, SAMPLE).stdout + run(GATE, SAMPLE).stderr)
        for path in (EN / "SKILL.md", ROOT / "README.md", EN / "references" / "scorecard.md"):
            self.assertIn("or be run with write isolation", read(path), path)
        for path in (KO / "SKILL.md", ROOT / "README.ko.md", KO / "references" / "scorecard.md"):
            self.assertIn("쓰기를 막고 돌릴 수 없는지", read(path), path)
        self.assertIn("after the void one", read(EN / "references" / "scorecard.md"))
        self.assertIn("after the void one", read(EN / "SKILL.md"))
        self.assertIn("무효 점수보다 나중에", read(KO / "references" / "scorecard.md"))
        self.assertIn("무효 점수보다 나중에", read(KO / "SKILL.md"))
        self.assertIn("every copy read before sending: yes", read(EN / "assets" / "run-log.md"))
        self.assertIn("보내기 전에 모든 복사본을 읽었음: 예", read(KO / "assets" / "run-log.md"))
        for folder in (EN, KO):
            prompt = read(folder / "assets" / "scorer-prompt.md")
            self.assertIn("refutations:", prompt)
            self.assertIn("open_defects_checked: {", prompt)
        self.assertNotIn("why it was never a defect (refuted)", read(EN / "assets" / "scorer-prompt.md"))
        self.assertIn("Rounds 11 to 15", read(EN / "references" / "case-studies.md"))
        self.assertIn("11차부터 15차까지", read(KO / "references" / "case-studies.md"))


class R17Tests(unittest.TestCase):
    """Round 17 and 0.9.2: scripts pass the grep pattern on standard input; refutations stay in the run log."""

    def test_checklist_names_stdin_form(self):
        self.assertIn("grep -naP -f - A.md", read(EN / "references" / "blinding-checklist.md"))
        self.assertIn("grep -naP -f - A.md", read(KO / "references" / "blinding-checklist.md"))
        self.assertIn('"-f", "-"', read(Path(__file__)))

    def test_broken_pattern_is_not_skipped(self):
        import os
        import shutil
        if not shutil.which("grep"):
            self.skipTest("grep not found")
        env = dict(os.environ, LC_ALL="C.UTF-8")
        probe = subprocess.run(["grep", "-qP", "a"], input=b"a\n", capture_output=True, env=env)
        if probe.returncode != 0:
            self.skipTest("grep -P not available")
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "A.md"
            f.write_bytes(b"x\n")
            bad = subprocess.run(["grep", "-naP", "-f", "-", str(f)], input=b"(\n", capture_output=True, env=env)
            self.assertEqual(bad.returncode, 2)  # the pipeline test asserts 0 or 1, so this would fail it

    def test_refutations_kept_out_of_scores_file(self):
        for folder, word in ((EN, "run log"), (KO, "실행 기록")):
            for rel in ("assets/scorer-prompt.md", "references/scorecard.md", "SKILL.md"):
                text = read(folder / rel)
                line = [l for l in text.splitlines() if l.lstrip().startswith("refutations:")]
                self.assertTrue(line, (folder, rel))
                self.assertIn(word, line[0], (folder, rel))
        data = json.loads(read(SAMPLE))
        data["scorers"][0]["refutations"] = "od1: never a defect"
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "s.json"
            p.write_text(json.dumps(data), encoding="utf-8")
            r = run(GATE, p)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("refutations", r.stdout + r.stderr)

    def test_r17_notes(self):
        self.assertIn("every scoring model from another company", read(ROOT / "README.md"))
        self.assertIn("다른 회사의 채점 모델 모두가", read(ROOT / "README.ko.md"))
        out = run(GATE, SAMPLE)
        self.assertIn("after the void one", out.stdout + out.stderr)


class R18Tests(unittest.TestCase):
    """Round 18 and 0.9.3: the README's owner-name edit keeps the tests green; examples are valid YAML."""

    def test_owner_name_substitution_keeps_suite_green(self):
        import os
        import shutil
        if "OWNER_NAME" not in read(ROOT / ".claude-plugin" / "plugin.json"):
            self.skipTest("OWNER_NAME already replaced, as the README says")
        with tempfile.TemporaryDirectory() as d:
            copy = Path(d) / "pkg"
            shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns("__pycache__"))
            for rel in (".claude-plugin/plugin.json", ".claude-plugin/marketplace.json", "LICENSE"):
                p = copy / rel
                text = p.read_text(encoding="utf-8")
                p.write_text(text.replace("OWNER_NAME", "Example Org"), encoding="utf-8")
            env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
            r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"], cwd=copy,
                               capture_output=True, text=True, encoding="utf-8", env=env)
            self.assertEqual(r.returncode, 0, r.stderr[-2000:])

    def test_refutations_examples_are_quoted(self):
        for folder in (EN, KO):
            for rel in ("SKILL.md", "references/scorecard.md"):
                line = [l for l in read(folder / rel).splitlines() if l.lstrip().startswith("refutations:")][0]
                self.assertTrue(line.split("refutations:", 1)[1].lstrip().startswith('"'), (folder, rel))

    def test_r18_notes(self):
        for folder in (EN, KO):
            checklist = read(folder / "references" / "blinding-checklist.md")
            for w in ("set -o pipefail", "grep -naP -f - A.md | cat -v", r"\x{2000}-\x{200A}", r"\x{3000}"):
                self.assertIn(w, checklist, (folder, w))
            self.assertIn("realpath", read(folder / "references" / "cli-recipes.md"))
            self.assertIn("diff -u … | cat -v", read(folder / "SKILL.md"))
        self.assertIn("each company's models propose a rubric", read(ROOT / "README.md"))
        self.assertIn("회사마다 채점표 제안", read(ROOT / "README.ko.md"))
        self.assertIn("replacement blind score was made after the void one.", read(GATE))
        for path in (ROOT / "README.md", ROOT / "README.ko.md"):
            self.assertIn(VERSION, read(path), path)


if __name__ == "__main__":
    unittest.main()
