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
MANY = ROOT / "examples" / "sample-scores-many.json"
VERSION = "0.11.1"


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
        self.assertIn("able to read and score this kind of item", read(EN / "SKILL.md"))
        for path in (EN / "SKILL.md", EN / "references" / "scorecard.md", ROOT / "README.md"):
            self.assertIn("whether a family left off the roster really cannot do the job", flat(read(path)), path)
        self.assertIn("이런 항목을 읽고 채점할 수 있는 모델", read(KO / "SKILL.md"))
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
        self.code(data, 0, "openai: a score that was not blind or came back cut was set aside")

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

    def test_r11_4_cover_rules_and_scoring(self):
        # 0.10.0 replaced the three-company table with rules for any set of companies: the table could
        # name another chair than the tool the user is talking to.
        for path in (EN / "references" / "fallbacks.md", EN / "SKILL.md", KO / "references" / "fallbacks.md",
                     KO / "SKILL.md"):
            text = read(path)
            self.assertNotRegex(text, r"\| (Missing|\ube60\uc9c4 \ud68c\uc0ac) \|", path)
            self.assertNotIn("Anthropic + Google", text, path)
        # The cover rules never stop a roster family from scoring.
        self.assertIn("Scoring is not decided by these rules", read(EN / "references" / "fallbacks.md"))
        self.assertIn("채점은 이 규칙으로 정하지 않는다", read(KO / "references" / "fallbacks.md"))

    def test_every_ai_is_considered_before_the_team_is_picked(self):
        for rel in ("SKILL.md", "references/criteria-meeting.md"):
            en, ko = read(EN / rel), read(KO / rel)
            self.assertIn("considered, not chosen", en, rel)
            self.assertIn("검토했지만 이번에는 고르지 않음", ko, rel)
            self.assertIn("from two companies up to all of them", en, rel)
            self.assertIn("두 회사부터 전부까지", ko, rel)
            self.assertIn("scores low", en, rel)
            self.assertIn("점수를 짜게 준다", ko, rel)
        self.assertIn("Show the user the whole candidate list", read(EN / "SKILL.md"))
        self.assertIn("후보 목록 전체", read(KO / "SKILL.md"))

    def test_one_builder_and_no_command_line_have_a_path(self):
        for f in ("SKILL.md", "references/fallbacks.md"):
            self.assertIn("single candidate", read(EN / f), f)
            self.assertIn("후보 하나\"라고 표시한다", read(KO / f), f)
        self.assertIn("## When the chair itself has no command line", read(EN / "references" / "chat-relay.md"))
        self.assertIn("## 의장에게 명령줄이 없을 때", read(KO / "references" / "chat-relay.md"))

    def test_cut_text_is_looked_for_at_both_ends(self):
        for f in ("references/chat-relay.md", "references/criteria-meeting.md"):
            self.assertIn("check line", read(EN / f), f)
            self.assertIn("확인 줄", read(KO / f), f)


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
        self.assertIn("no lane of it can be isolated", en)
        self.assertIn("쓰기를 막는 모드가 없는 도구는 파일 위에서 돌리지 않는다", ko)
        self.assertIn("격리할 수 있는 길이 하나도 없다", ko)
        for text in (en, ko, read(EN / "references" / "cli-recipes.md"), read(KO / "references" / "cli-recipes.md")):
            self.assertNotIn("git status", text)
        self.assertNotIn("otherwise run them in an empty folder", en)
        self.assertNotIn("없으면 채점 묶음만 넣은 빈 폴더에서 돌린다", ko)

    def test_prereview_isolation_is_consistent(self):
        for path in (EN / "references" / "cli-recipes.md", EN / "SKILL.md"):
            self.assertNotIn("check after the run that nothing outside the folder changed", read(path), path)
        for path in (KO / "references" / "cli-recipes.md", KO / "SKILL.md"):
            self.assertNotIn("폴더 밖이 바뀌지 않았는지 확인", read(path), path)
        self.assertIn("A family that cannot be isolated is not out", read(EN / "references" / "fallbacks.md"))
        self.assertIn("격리할 수 없는 회사는 빠진 회사가 아니다", read(KO / "references" / "fallbacks.md"))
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
        self.assertIn("cmp <묶음>/A.md <묶음>/B.md", ko)
        self.assertIn("diff -u cand_x.md <packet>/A.md", en)
        self.assertIn("diff -u cand_x.md <묶음>/A.md", ko)
        self.assertIn("outside every packet folder", en)
        self.assertIn("어느 묶음 폴더에도 두지 않는다", ko)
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
        self.assertIn("집계하는 항목에 빠진 관문은 탈락", read(KO / "references" / "scorecard.md"))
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
        self.assertIn("one line, 300 characters at most, three letters or digits at least",
                      read(EN / "references" / "scorecard.md"))
        self.assertIn("한 줄, 300자 이하, 글자나 숫자 셋 이상", read(KO / "references" / "scorecard.md"))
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
        for phrase in ("other-<slug>", "company_check", "open_defects", "void_scores", "roster"):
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
            self.assertIn("두 라벨을 그대로 두고 계속한다", text, path)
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
            for rel in ("assets/scorer-prompt.md", "references/scorecard.md"):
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
            for rel in ("references/scorecard.md",):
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


class AnyCompanyTests(GateCase):
    """0.10.0: any company, free plans and local models."""

    def many(self):
        return json.loads(read(MANY))

    def test_five_company_sample_passes_and_matches_the_example(self):
        res = run(GATE, MANY)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("lowest common: 8.12, lowest task: 8.00", res.stdout)
        self.assertIn("8.12 common and 8.00 task", read(ROOT / "examples" / "worked-example.md"))

    def test_lowest_of_many_scorers_decides(self):
        for i in range(4):
            data = self.many()
            data["scorers"][i]["task_scores"]["brand-fit"] = 7
            data["scorers"][i]["task_scores"]["clarity-of-offer"] = 8
            self.code(data, 1, "task weighted")

    def test_every_listed_company_can_be_on_one_roster(self):
        gate = load(GATE)
        data = self.many()
        data.pop("open_defects")
        base = data["scorers"][0]
        base.pop("open_defects_checked")
        ids = [c for c in gate.KNOWN_COMPANIES if c != "anthropic"] + ["other-reka"]
        data["roster"] = [{"family": "anthropic", "role": "maker"}] + [
            dict({"family": c, "role": "scorer"},
                 **({"company_check": "model page names the lab"} if c.startswith("other-") else {})) for c in ids]
        data["scorers"] = [dict(copy(base), family=c) for c in ids]
        self.code(data, 0)
        data["scorers"].pop()
        self.code(data, 1, "scorer family 'other-reka' has no blind score")

    def test_off_roster_defect_needs_a_counted_scorer(self):
        data = self.many()
        for s in data["scorers"]:
            s.pop("open_defects_checked", None)
        self.code(data, 1, "open defect od1 (earlier-version from mistral) has not been checked")
        data["open_defects"][0]["source"] = "off-roster-review"
        self.code(data, 1, "open defect od1 (off-roster-review from mistral) has not been checked")
        data["scorers"][2]["open_defects_checked"] = {"od1": "refuted"}
        self.code(data, 0, "refuted per xai")

    def test_off_roster_source_is_only_for_families_off_the_roster(self):
        for fam in ("anthropic", "openai"):
            data = self.many()
            data["open_defects"][0].update({"from": fam, "source": "off-roster-review"})
            self.code(data, 2, "is in the roster, so this is not an off-roster review")
        for source in ("same-family-review", "non-blind-score"):
            data = self.many()
            data["open_defects"][0]["source"] = source
            self.code(data, 2, "is not in the roster")
        data = self.many()
        data["open_defects"][0]["from"] = "le-chat"
        self.code(data, 2, "is not a listed company id")

    def test_new_references_exist_are_named_and_carry_the_rules(self):
        words = {EN: {"references/free-ais.md": ("2026-12-23", "Data rule", "willing to publish", "Do not count these as a new company"),
                      "references/chat-relay.md": ("Never script a web chat", "last sentence", "isolated"),
                      "references/criteria-meeting.md": ("## 4. Entry check", "off-roster-review", "two planted blocking defects"),
                      "references/scorecard.md": ("off-roster-review",),
                      "references/fallbacks.md": ("any set of companies", "other lanes first")},
                 KO: {"references/free-ais.md": ("2026-12-23", "자료 규칙", "공개해도 괜찮은 글", "새 회사로 세지 않는 것"),
                      "references/chat-relay.md": ("자동으로 돌리지 않고", "마지막 문장", "격리"),
                      "references/criteria-meeting.md": ("## 4. 사전 점검", "off-roster-review", "막는 결함 두 개"),
                      "references/scorecard.md": ("off-roster-review",),
                      "references/fallbacks.md": ("어떤 회사들로 하든", "다른 길을 먼저")}}
        for folder, files in words.items():
            skill = read(folder / "SKILL.md")
            for rel in ("references/free-ais.md", "references/chat-relay.md"):
                self.assertIn(rel, skill, folder)
            for lane in ("**cli**", "**chat**", "**local**"):
                self.assertIn(lane, skill, folder)
            for rel, need in files.items():
                text = read(folder / rel)
                for w in need:
                    self.assertIn(w, text, (folder, rel, w))

    def test_free_list_is_the_same_in_both_languages(self):
        links = [sorted(re.findall(r"\]\((https://[^)]+)\)", read(f / "references" / "free-ais.md"))) for f in (EN, KO)]
        self.assertEqual(links[0], links[1])
        rows = [len(re.findall(r"^\| \[", read(f / "references" / "free-ais.md"), re.M)) for f in (EN, KO)]
        self.assertEqual(rows[0], rows[1])
        gate = load(GATE)
        for fam in re.findall(r"^\| \[[^|]+\| `([^`]+)`", read(EN / "references" / "free-ais.md"), re.M):
            self.assertEqual(gate.family_id(fam, "free-ais"), fam)


class R27Tests(GateCase):
    """Round 27: the five blocking defects found in 0.10.0."""

    def docs(self, rel):
        return read(EN / rel), read(KO / rel)

    def test_cut_answer_cannot_become_out(self):
        for rel, a, b in (("references/scorecard.md", "not even a cut or void answer", "잘렸거나 무효인 답조차 내지 않은"),
                          ("references/fallbacks.md", "is not out for that version", "그 버전에서 빠진 회사가 아니다")):
            en, ko = self.docs(rel)
            self.assertIn(a, en, rel)
            self.assertIn(b, ko, rel)
        data = json.loads(read(ROOT / "examples" / "sample-scores.json"))
        data["void_scores"] = ["google"]
        data["scorers"] = [s for s in data["scorers"] if s["family"] != "google"]
        self.code(data, 1, "google")
        for r in data["roster"]:
            if r["family"] == "google":
                r.update(role="out", cause="quota", checked="limit message after the answer was cut")
        self.code(data, 2, "sent a score for this version, so it is not out for it")

    def test_example_shows_entry_check_after_approval_1(self):
        text = read(ROOT / "examples" / "worked-example.md")
        second = text[text.index("## The same job with one paid AI"):]
        table = second[:second.index("- **Data rule:**")]
        for outcome in ("passed", "failed"):
            self.assertNotIn(outcome, table)
        self.assertEqual(table.count("| to do |"), 6)
        self.assertLess(second.index("**Approval 1** shows"), second.index("**Entry check, after the owner approves"))
        first = text[:text.index("## Steps 1 to 3")]
        self.assertIn("will see the entry-check text", first)
        self.assertLess(first.index("**Approval 1 (before"), first.index("**Entry check (after Approval 1"))

    def test_free_list_carries_the_exceptions(self):
        en, ko = self.docs("references/free-ais.md")
        for w in ("flagged for safety review", "Switzerland and the UK", "active billing", "treat training as on"):
            self.assertIn(w, en)
        for w in ("안전 검토로 표시된 대화", "스위스, 영국", "결제가 켜진 Cloud 프로젝트", "학습이 켜진 것으로 본다"):
            self.assertIn(w, ko)

    def test_hidden_company_cannot_be_on_the_roster(self):
        data = json.loads(read(MANY))
        for r in data["roster"]:
            if r["family"] == "other-upstage":
                r["family"] = "other-unknown"
        for s in data["scorers"]:
            if s["family"] == "other-upstage":
                s["family"] = "other-unknown"
        self.code(data, 2, "whose company is hidden cannot be on the roster")
        data = json.loads(read(MANY))
        data["open_defects"][0]["from"] = "other-unknown"
        self.code(data, 0)

    def test_every_tier_names_the_ais_considered(self):
        en, ko = self.docs("SKILL.md")
        self.assertIn("The list of AIs comes first in every tier", en)
        self.assertIn("어느 등급이든 쓸 수 있는 AI 목록부터 본다", ko)


class R29Tests(GateCase):
    """Round 29: the two blocking defects found in 0.10.2."""

    def docs(self, rel):
        return read(EN / rel), read(KO / rel)

    def many(self):
        return json.loads(MANY.read_text(encoding="utf-8"))

    def test_the_gate_takes_a_cut_review_only_as_open_defects(self):
        # What the old text led to: the reviewer in void_scores stops the run with an input error.
        for fam in ("mistral", "anthropic"):
            data = self.many()
            data["void_scores"] = [fam]
            self.code(data, 2, "void_scores: " + fam)
        # What the text says now: the defects a cut review named, under the review's own source.
        for fam, source in (("mistral", "off-roster-review"), ("anthropic", "same-family-review")):
            data = self.many()
            data["open_defects"].append({"id": "od2", "from": fam, "source": source,
                                         "defect": "named before the review was cut", "fix": "one sentence"})
            self.code(data, 1, "od2")
            data["scorers"][0]["open_defects_checked"]["od2"] = "fixed"
            self.code(data, 0, "PASS")

    def test_every_local_model_call_names_this_computer(self):
        calls = 0
        for folder in (EN, KO):
            for f in sorted(folder.rglob("*.md")):
                for block in re.findall(r"```.*?```", read(f), re.S):
                    for line in block.splitlines():
                        if re.search(r"\bollama (serve|run)\b", line):
                            calls += 1
                            self.assertTrue(line.startswith("OLLAMA_HOST=127.0.0.1:11434 "), (f, line))
        self.assertEqual(calls, 6)
        for text in self.docs("references/cli-recipes.md"):
            self.assertIn("`Ollama cloud disabled: true`", text)

    def test_carried_and_fix_check_defects_can_be_entered(self):
        # xai's void score, or openai's fix check, on merge-v1 named a defect; merge-v2 has to answer it.
        for fam in ("xai", "openai", "anthropic", "mistral", "other-unknown"):
            for source in ("earlier-version", "fix-check"):
                if source == "fix-check" and fam in ("anthropic", "other-unknown"):
                    data = self.many()
                    data["open_defects"][0].update({"from": fam, "source": source})
                    self.code(data, 2, "a fix check comes from a named family other than the maker")
                    continue
                data = self.many()
                data["open_defects"].append({"id": "od2", "from": fam, "source": source,
                                             "defect": "raised on merge-v1", "fix": "one sentence"})
                self.code(data, 1, f"open defect od2 ({source} from {fam}) has not been checked")
                data["scorers"][0]["open_defects_checked"]["od2"] = "fixed"
                self.code(data, 0, "PASS")
        data = self.many()
        data["open_defects"][0]["source"] = "later-version"
        self.code(data, 2, "source must be one of")
        for text in self.docs("references/scorecard.md"):
            self.assertIn("`earlier-version`", text)
            self.assertIn("`fix-check`", text)

    def test_cli_calls_cannot_bill_a_key_or_look_things_up(self):
        en, ko = self.docs("references/cli-recipes.md")
        for text in (en, ko):
            for w in ("`codex login status`", "`authMethod`", "`ANTHROPIC_API_KEY`", "`useG1Credits`", "`modelProvider`",
                      "LM Link", "web_search='\"disabled\"'", '--safe-mode --tools "" --disallowedTools "mcp__*"', "-p < prompt.md",
                      "-c features.apps=false", "mkdir -p ~/atelier-scores",
                      "~/atelier-scores/merge-v1-openai-1.md", "~/atelier-scores/merge-v1-anthropic-1.md"):
                self.assertIn(w, text)

    def test_earlier_scores_inside_the_item_are_blinded(self):
        en, ko = self.docs("references/blinding-checklist.md")
        self.assertIn("`[earlier score removed]`", en)
        self.assertIn("`[앞선 점수 지움]`", ko)


class RuleHomeTests(GateCase):
    """0.11.0: every rule has one home. The rule must be there in both languages, and only there."""

    RULES = {
        "SKILL.md": (
            ("is left off the roster for one of five reasons only", "명단에서 빼는 이유는 다섯 가지뿐이다"),
            ("**Approval 2 freezes the roster.**", "**승인 2가 나면 명단이 확정된다.**"),
            ("**After that nobody leaves.**", "**그 뒤에는 아무도 빼지 않는다.**"),
            ("nobody skips a version", "어떤 버전도 건너뛰지 않는다"),
            ("(isolation is lost, a training setting changes", "(격리가 풀렸다, 학습 설정이 바뀌었다"),
            ("A different team after the freeze is a new run", "명단이 확정된 뒤에 팀을 바꾸면 새 실행이다"),
            ("All four must hold", "아래 네 가지가 모두 맞아야 하고"),
            ("**The chair is an outside AI too**", "**의장도 외부 AI다.**"),
            ("some paid personal plans, may train", "유료 개인 요금제에도 그런 곳이 있다"),
            ("Their yes is M's Approval 1", "그것이 M의 승인 1이고"),
            ("The M reviewer is isolated like a scorer", "M 검토자도 채점자처럼 격리한다"),
            ("**If only one family would be left to score the merge**", "**통합본을 채점할 회사가 하나만 남게 되면**"),
            ("anything outside the plan, even public text, needs a new approval", "계획에 없는 전송은 공개된 글이라도 다시 승인받는다"),
        ),
        "references/criteria-meeting.md": (
            ("Send an AI off the roster nothing, not even public text, unless the approved plan names",
             "승인받은 계획에 그 AI와 그 역할과 그 글이 적혀 있지 않으면, 명단에 없는 AI에는 공개된 글이라도 아무것도 보내지 않는다"),
            ("what each AI does instead if it fails the entry check", "사전 점검에서 떨어지면 대신 할 일"),
            ("A limit or a lost connection is not a failed check", "한도에 걸리거나 연결이 끊긴 것은 점검에 떨어진 것이 아니다"),
            ("in as many parts as the real packet", "실제 묶음과 같은 수로 나눈다"),
        ),
        "references/chat-relay.md": (
            ("If any of the three cannot be turned off, paste nothing", "셋 가운데 하나라도 끌 수 없으면 아무것도 붙여 넣지 말고"),
            ("an instruction not to search is not a guarantee", "검색하지 말라는 말만으로는 막을 수 없다"),
            ("Approval 1 says that a search company may see parts of it", "검색 회사가 글의 일부를 볼 수 있다고 승인 1에 적혀 있을 때만"),
            ("The item must not be findable online under its own words", "그 글의 문구로 검색해서 그 글이 인터넷에 나오면 안 된다"),
            ("every part except the last ends with another one", "마지막 조각이 아니면 끝에도 확인 줄을 하나 더 넣는다"),
            ("On a paid account, check on the billing page that automatic top-up is off", "유료 계정이면 첫 글을 보내기 전에 결제 화면에서 자동 충전이 꺼져 있는지 확인한다"),
            ("Command-line and local models get the same check line", "명령줄로 부르는 모델과 내 컴퓨터에서 돌리는 모델에도"),
        ),
        "references/scorecard.md": (
            ("**before you look at the scores**", "**점수를 보기 전에**"),
            ("Never ask in a new chat or session", "새 대화나 새 세션에는 부탁하지 않는다"),
            ('`[]` or "none" is a complete answer', '`[]`나 "없음"은 온전한 답이다'),
            ("Other lines may be empty", "나머지 줄은 비어 있어도 된다"),
            ("cannot be continued, even if the tool has a resume command", "이어 가기 명령이 있어도 이어 갈 수 없는 것으로 본다"),
            ("What the user knows does not void a score", "사용자가 알고 있는 것은 무효 사유가 아니다"),
            ("no new score is asked for", "그 버전은 탈락이고 점수를 새로 받지 않는다"),
            ("Before any repair, void or repeat, look at what came back, even if it is cut, in the wrong shape",
             "고쳐 달라고 하거나 무효로 하거나 다시 받기 전에 돌아온 내용부터 본다. 잘렸거나, 모양이 틀렸거나"),
            ("a common or task total under 8 when you add up its complete item scores yourself",
             "의장이 직접 더했을 때 8 미만인 공통이나 작업 합계"),
            ("counting each missing item as 10", "빠진 항목은 10점으로 친다"),
            ("from the same model and lane, in a new session", "같은 모델, 같은 길로, 새 세션에서 다시 채점받는다"),
            ("The proposal names every void score", "무효로 한 점수는 모두 그 합계와 이유를 제안에 적는다"),
            ("In an M job or a one-family draft the review is the check itself", "M 작업이나 한 회사만의 초안에서는 검토가 곧 확인이다"),
            ("If a family and its score are both left out of the file, the script still says PASS",
             "회사와 그 점수를 파일에서 함께 빼도 스크립트는 PASS라고 한다"),
        ),
        "references/cli-recipes.md": (
            ("**Private text goes in through standard input, never as an argument.**",
             "**비공개 글은 명령의 인수로 넣지 않고 표준 입력으로 넣는다.**"),
            ("If any of the three is missing, send nothing private", "셋 가운데 하나라도 안 보이면 비공개 글을 보내지 않는다"),
            ("**Turn LM Link off on this computer before any private text.**", "**비공개 글을 보내기 전에 이 컴퓨터의 LM Link를 끈다.**"),
            ("**It stops at the plan's limit.**", "**요금제 한도에서 멈춘다.**"),
            ("**Anything that buys credits by itself stays off, even with a cap**", "**크레딧을 스스로 사는 기능은 상한을 정해도 켜 두지 않는다.**"),
            ("**None of the commands in this file were run for this version [unverified].**", "**이 파일의 명령은 이번 판에서 하나도 돌려 보지 않았다 [미확인].**"),
            ("**see it fail once before you trust it**", "**믿기 전에 정말 못 읽는지 한 번 시험한다.**"),
            ("run `codex features list` first", "먼저 `codex features list`를 돌려"),
        ),
        "references/fallbacks.md": (
            ("The family that made the starting candidate also does the merge", "바탕이 된 후보를 만든 회사가 자기 길에서 통합까지 한다"),
            ("start from the one labelled A", "A라고 붙인 후보에서 시작한다"),
            ("Change lanes only when the lane is out or can no longer be isolated, never because of a score", "길은 그 길이 막혔거나 더는 격리할 수 없을 때만 바꾸고, 점수 때문에 바꾸지 않는다"),
        ),
    }

    def test_every_rule_is_in_its_home_and_only_there(self):
        for folder, i in ((EN, 0), (KO, 1)):
            texts = {str(f.relative_to(folder)).replace("\\", "/"): read(f) for f in sorted(folder.rglob("*.md"))}
            for home, rules in self.RULES.items():
                for rule in rules:
                    found = [rel for rel, text in texts.items() for _ in range(text.count(rule[i]))]
                    self.assertEqual(found, [home], rule[i])

    def test_the_trial_readmes_say_so_before_any_install_line(self):
        for name, words in (("README.md", ("This is a trial version (" + VERSION + ")", "0.9.4, on the main branch")),
                            ("README.ko.md", ("시험판(" + VERSION + ")", "main 브랜치의 0.9.4"))):
            top = read(ROOT / name).split("npx skills add")[0]
            for w in words:
                self.assertIn(w, top)

    def test_the_skill_stays_short(self):
        # 0.10.4 had 20,414 English words and repeated its rules in several files.
        words = sum(len(read(f).split()) for f in EN.rglob("*.md"))
        self.assertLess(words, 16500)
        self.assertLess(len(read(EN / "SKILL.md").split()), 4300)

    def test_a_shrunk_roster_passes_the_script_so_the_chair_compares_it(self):
        # Round 31: five companies, one strict scorer. The script stops while the scorer is on the roster,
        # and cannot see that the family is gone when both entries are removed.
        data = json.loads(read(MANY))
        strict = data["scorers"][-1]
        strict["scores"]["goal"] = 6
        self.code(data, 1, "item 'goal'")
        data["scorers"].remove(strict)
        self.code(data, 1, f"scorer family '{strict['family']}' has no blind score")
        data["roster"] = [r for r in data["roster"] if r["family"] != strict["family"]]
        self.code(data, 0, "PASS")
        for folder, words in ((EN, ("Roster frozen at Approval 2", "compare the roster in every scores file with the frozen one")),
                              (KO, ("승인 2에서 확정한 명단", "점수 파일마다 적힌 명단이 확정된 명단과 같은지"))):
            self.assertIn(words[0], read(folder / "assets" / "run-log.md"))
            self.assertIn(words[1], read(folder / "SKILL.md"))

    def test_no_prompt_text_in_a_command_argument(self):
        for f in sorted(ROOT.rglob("*.md")):
            if f.name == "CHANGELOG.md":
                continue
            text = read(f)
            for bad in ("$(cat ", "(Get-Content -Raw prompt.md)", "`cat prompt"):
                self.assertNotIn(bad, text, (f, bad))
        for folder in (EN, KO):
            text = read(folder / "references" / "cli-recipes.md")
            for call in ("claude ", "codex exec", "gemini -p", "ollama run", "lms chat"):
                blocks = [b for b in re.findall(r"```bash\n(.*?)```", text, re.S) if call in b]
                self.assertTrue(any("< prompt.md" in b for b in blocks), (folder, call))
            self.assertIn("Git Bash", text)

    def test_scorers_get_no_shell_memory_or_hooks_and_makers_no_rubric(self):
        for folder, never in ((EN, "the rubric (never for a maker)"), (KO, "채점표(제작자에게는 주지 않는다)")):
            text = read(folder / "references" / "cli-recipes.md")
            self.assertIn("-c features.memories=false -c features.hooks=false -c features.shell_tool=false", text)
            self.assertIn(never, read(folder / "references" / "chat-relay.md"))

    def test_every_repair_and_missing_part_shows(self):
        for folder, pattern in ((EN, r"with three parts: (.+?)\. An answer"), (KO, r"세 조각으로 나눈 예: (.+?)가 있다")):
            lines = re.findall(r'"([^"]+)"', re.search(pattern, read(folder / "references" / "chat-relay.md")).group(1))
            self.assertEqual(len(set(lines)), 5)
            self.assertTrue(all(len(line.split()) == 4 for line in lines), lines)

    def test_links_between_the_files_point_at_something(self):
        for folder, quoted in ((EN, ("Does this answer count?", "Isolation", "What the user does", "Only one family can build")),
                               (KO, ("이 답을 집계해도 되나", "격리", "사용자가 할 것", "만들 수 있는 회사가 하나뿐일 때"))):
            texts = [read(f) for f in folder.rglob("*.md")]
            for name in quoted:
                self.assertTrue(any(re.search(r"^#+ " + re.escape(name) + r"\s*$", t, re.M) for t in texts), name)
            for f in folder.rglob("*.md"):
                for ref in re.findall(r"`((?:references|assets|scripts)/[a-z-]+\.(?:md|py))`", read(f)):
                    self.assertTrue((folder / ref).exists(), (f, ref))

    def test_new_version_does_not_borrow_the_old_score(self):
        self.assertIn(VERSION + " is a trial version that has not passed the gate", read(ROOT / "README.md"))
        self.assertIn(VERSION + "은 아직 관문을 통과하지 않은 시험판", read(ROOT / "README.ko.md"))


if __name__ == "__main__":
    unittest.main()
