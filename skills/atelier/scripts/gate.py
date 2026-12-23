#!/usr/bin/env python3
"""Check a scores file against the atelier 8-point gate (tier L only).

WHAT THIS SCRIPT CHECKS
  Arithmetic   weighted totals as exact fractions with no rounding; for every
               counted scorer: every required gate "pass", common >= 8.0 and
               task >= 8.0 (judged on the lowest scorer, never the average),
               every item >= 7, zero blocking defects.
  Structure    required fields present, no unknown or repeated field, numbers
               in range, one version per file, every name in the plain form
               below.
  Roster       the step 0 roster as written: exactly one maker, every scorer
               family has a counted blind score, every family that is out has
               an allowed cause and a note on what was checked, and every open
               defect has been checked by a counted scorer.

WHAT THIS SCRIPT DOES NOT CHECK (the chair checks these; the run log records them)
  - Which company makes a model. The script
    cannot tell two names for one company apart.
    It accepts a listed company id exactly as written, or other-<slug> with a
    one-line "company_check" note, and judges nothing about spelling. The
    chair's roster check decides identity.
  - Whether a note is true. It refuses an empty, hidden or multi-line
    "checked" or "company_check" note, but cannot tell whether what the note
    says happened: a family marked out for "quota" with a note that really
    says it was not invited still passes here. Whether each out note and
    company note is true is the chair's check.
  - Whether a family left off the roster really cannot do the job, or
    cannot be run with write isolation. The
    roster holds only families with a model able to read and score this kind
    of item and allowed to see the text; a family left off has its reason in
    the run log's step 0 table. A family missing here is never reported.
  - Whether each replacement blind score was made after the void one.
  - Whether a score was blind. Only blind, complete scores are entered; one that
    was not blind or came back cut is not entered at all (see void_scores and open_defects).
  - Whether the file copies the scorers' outputs faithfully and leaves none out.

NAMES
  Every name (candidate, gate, task item, family id, open defect id) is 1-40
  characters of a-z, 0-9 and "-", starting with a letter or digit. Nothing
  else is accepted, so invisible, combining, full-width and look-alike
  characters cannot appear in a name.

FAMILY IDS
  A listed company, exactly: anthropic openai google xai meta mistral deepseek
  alibaba moonshot zhipu microsoft amazon cohere baidu bytedance tencent nvidia
  perplexity. Write the company that trained the model, not the app or seller.
  Any other company: other-<slug>, with "company_check": "<how you checked>".
  A listed id may carry a "company_check" note too (step 0 records one for
  every family); the script prints it and judges nothing in it.

FILE (tier L)
{
  "tier": "L",
  "candidate": "merge-v1",
  "required_gates": ["g1", "g2"],
  "weights": {"goal": 25, "accuracy": 25, "feasibility": 20, "usability": 15, "risk": 15},
  "task_weights": {"tone": 60, "brevity": 40},
  "roster": [
    {"family": "anthropic", "role": "maker"},
    {"family": "openai", "role": "scorer"},
    {"family": "google", "role": "out", "cause": "quota", "checked": "usage limit message seen at 14:05"}
  ],
  "scorers": [
    {"family": "openai", "candidate": "merge-v1", "blind": true,
     "gates": {"g1": "pass", "g2": "pass"},
     "scores": {"goal": 8, "accuracy": 8, "feasibility": 8.5, "usability": 9, "risk": 8},
     "task_scores": {"tone": 8, "brevity": 9},
     "blocking_defects": []}
  ]
}
  roster        every family of the step 0 inventory for THIS version that
                has a model able to read and score this kind of item, each
                once (a family with no such model, one that cannot be run with
                write isolation, one that failed the entry check, or one
                the data rule does not allow or the approved plan did not
                choose is left off, with
                that reason written in the run log's step 0 table):
                "maker" (exactly one: the family that made, or for a merge
                merged, what is gated), "scorer" (must have a counted blind
                score), or "out" with "cause" ("quota", "subscription-ended"
                or "connection-failed") and "checked" (what was seen). Any
                other cause value is refused; the script cannot judge whether
                the "checked" note is true.
                An other-<slug> entry also needs "company_check"; a listed id
                may have one.
  void_scores   optional: families whose score for this version was not blind
                or came back cut.
                The score itself is not entered; the family stays a scorer,
                cannot be out, and must send a blind score.
  open_defects  optional: blocking defects raised outside the counted scores,
                {"id": "od1", "from": "<family>", "source": "same-family-review"
                or "non-blind-score" or "off-roster-review" (a family that is not
                in the roster) or "earlier-version" (carried over from the
                version before the revision, any family) or "fix-check" (from
                the family that checked the fixes, never the maker),
                "defect": "...", "fix": "..."}. Each fails the run until a
                counted scorer entry lists it in
                "open_defects_checked": {"od1": "fixed"} (or "refuted").
  scorers       one blind entry per scorer family. A second entry with
                "rescore": true is allowed only for a family whose first
                common or task total differs from another family's by more
                than 2 (the one allowed rescore; either or both of the two
                families may rescore once; when both rescore, their own
                first totals must differ by more than 2), with a top-level
                "deciding_check" note. The rescore then counts instead of the
                first entry, which stays in the file. A note is printed when a
                rescore no longer lists a blocking defect that the same
                family's first entry listed.

Usage:   python3 gate.py scores.json
Exit:    0 pass, 1 fail, 2 bad input. Standard library only.
"""
import json
import re
import sys
from decimal import Decimal, InvalidOperation, localcontext
from fractions import Fraction

PASS_SCORE = Fraction(8)
ITEM_FLOOR = Fraction(7)
RESCORE_GAP = Fraction(2)
COMMON_WEIGHTS = {"goal": 25, "accuracy": 25, "feasibility": 20, "usability": 15, "risk": 15}

# The fixed list of company ids. Exact match only: the script never compares spellings.
KNOWN_COMPANIES = ("anthropic", "openai", "google", "xai", "meta", "mistral", "deepseek", "alibaba",
                   "moonshot", "zhipu", "microsoft", "amazon", "cohere", "baidu", "bytedance", "tencent",
                   "nvidia", "perplexity")
OTHER_PREFIX = "other-"
UNKNOWN = "other-unknown"  # only as the "from" of an off-roster review, never in the roster
NAME = re.compile(r"[a-z0-9][a-z0-9-]{0,39}")
SLUG = re.compile(r"[a-z0-9][a-z0-9-]*")
ROLES = ("maker", "scorer", "out")
CAUSES = {"quota": "usage used up",
          "subscription-ended": "subscription ended",
          "connection-failed": "connection failed again after one retry"}
SOURCES = ("same-family-review", "non-blind-score", "off-roster-review", "earlier-version", "fix-check")
VERDICTS = ("fixed", "refuted")
# Fillers are letters to Python but print as nothing; they never count in a note.
FILLERS = {"\u115f", "\u1160", "\u3164", "\uffa0", "\u2800"}

TOP_KEYS = {"tier", "candidate", "required_gates", "weights", "task_weights", "roster", "void_scores",
            "open_defects", "deciding_check", "scorers"}
TOP_REQUIRED = ("tier", "candidate", "required_gates", "weights", "task_weights", "roster", "scorers")
OLD_KEYS = {"subscribed_families", "maker_families", "missing_families", "expected_scorer_families",
            "other_companies", "fallback"}
SCORER_KEYS = {"family", "candidate", "blind", "rescore", "gates", "scores", "task_scores", "blocking_defects",
               "open_defects_checked", "weighted", "task_weighted", "strength", "biggest_failure_risk",
               "unverified"}
SCORER_REQUIRED = ("family", "candidate", "blind", "gates", "scores", "task_scores", "blocking_defects")
DEFECT_KEYS = {"defect", "fix"}
OPEN_KEYS = {"id", "from", "source", "defect", "fix"}

NOT_CHECKED = ("not checked by this script (the chair's record): which company makes each model, "
               "whether each score was blind, whether each out note and company note is true, "
               "whether a family left off the roster really cannot do the job "
               "or be run with write isolation, "
               "whether each replacement blind score was made after the void one, "
               "whether each earlier-version defect was raised on an earlier version, "
               "and whether this file copies every scorer output")


class InputError(ValueError):
    pass


def name(value, who, what="name"):
    """A plain ASCII name. fullmatch, so a trailing newline is refused too."""
    if not isinstance(value, str) or not NAME.fullmatch(value):
        raise InputError(f"{who}: {what} {value!r} must be 1-40 characters of a-z, 0-9 and '-', "
                         "starting with a letter or digit")
    return value


def family_id(value, who):
    """A listed company id exactly, or other-<slug>. No spelling is judged."""
    name(value, who, "family id")
    if value in KNOWN_COMPANIES:
        return value
    slug = value[len(OTHER_PREFIX):]
    if value.startswith(OTHER_PREFIX) and SLUG.fullmatch(slug):
        if slug in KNOWN_COMPANIES:
            raise InputError(f"{who}: {value!r} names a listed company; write {slug!r}")
        return value
    raise InputError(f"{who}: {value!r} is not a listed company id. Write the company that trained the model, "
                     "exactly as one of: " + " ".join(KNOWN_COMPANIES)
                     + "; or other-<slug> with a company_check note")


def note(value, who, what):
    """A one-line printable note with at least three letters or digits. The script cannot tell
    whether the note is true; it only refuses an empty, hidden or multi-line one."""
    if not isinstance(value, str) or not value.strip():
        raise InputError(f"{who}: {what} is required: one line saying what was checked")
    if len(value) > 300 or not value.isprintable():
        raise InputError(f"{who}: {what} must be one printable line of at most 300 characters")
    if sum(1 for ch in value if ch.isalnum() and ch not in FILLERS) < 3:
        raise InputError(f"{who}: {what} needs at least three letters or digits")
    return value.strip()


def exact_keys(obj, allowed, who, required=()):
    if not isinstance(obj, dict):
        raise InputError(f"{who}: must be an object")
    extra = sorted(set(obj) - set(allowed))
    if extra:
        raise InputError(f"{who}: unknown field(s) {', '.join(map(repr, extra))}; check the spelling")
    missing = [k for k in required if k not in obj]
    if missing:
        raise InputError(f"{who}: missing field(s) {', '.join(map(repr, missing))}")


def number(value, who, lo=None, hi=None):
    """Return an exact Fraction. JSON decimals arrive as Decimal, so 7.9999999999 stays below 8."""
    if isinstance(value, bool) or not isinstance(value, (int, Decimal)):
        raise InputError(f"{who}: {value!r} is not a number")
    if isinstance(value, Decimal) and (not value.is_finite() or abs(value.adjusted()) > 50
                                       or len(value.as_tuple().digits) > 200):
        text = str(value)
        raise InputError(f"{who}: {text if len(text) <= 20 else text[:20] + '...'} has too many digits "
                         "or is out of range")
    if isinstance(value, int) and abs(value) > 10**12:
        raise InputError(f"{who}: {value} is out of range")
    v = Fraction(value)
    if lo is not None and v < lo:
        raise InputError(f"{who}: {value} is below {lo}")
    if hi is not None and v > hi:
        raise InputError(f"{who}: {value} is above {hi}")
    return v


def check_weights(weights, label, min_items, max_items):
    if not isinstance(weights, dict) or not min_items <= len(weights) <= max_items:
        raise InputError(f"{label} must be an object with {min_items}-{max_items} items")
    vals = {}
    for k, v in weights.items():
        name(k, label, "item name")
        vals[k] = number(v, f"{label}.{k}", lo=0)
        if vals[k] == 0:
            raise InputError(f"{label}.{k}: every weight must be above 0")
    total = sum(vals.values())
    if total != 100:
        raise InputError(f"{label} must sum to exactly 100 (got {show(total)})")
    return vals


def weighted(scores, weights, who, label):
    if not isinstance(scores, dict):
        raise InputError(f"{who}: {label} scores must be an object")
    missing = [k for k in weights if k not in scores]
    extra = [k for k in scores if k not in weights]
    if missing or extra:
        raise InputError(f"{who}: {label} items must be exactly {', '.join(weights)}"
                         + (f"; missing {', '.join(missing)}" if missing else "")
                         + (f"; unknown {', '.join(map(repr, extra))}" if extra else ""))
    vals = {k: number(scores[k], f"{who} {label}.{k}", 0, 10) for k in weights}
    return sum(vals[k] * weights[k] for k in weights) / 100, vals


def check_defects(defects, who):
    """A blocking defect is a non-empty text, or {"defect": "...", "fix": "..."} (fix optional).
    Returns the defect texts, stripped, in order."""
    if not isinstance(defects, list):
        raise InputError(f"{who}: blocking_defects must be a list (use [] for none)")
    texts = []
    for j, d in enumerate(defects, 1):
        if isinstance(d, str) and d.strip():
            texts.append(d.strip())
            continue
        if (isinstance(d, dict) and set(d) <= DEFECT_KEYS and isinstance(d.get("defect"), str)
                and d["defect"].strip() and isinstance(d.get("fix", ""), str)):
            texts.append(d["defect"].strip())
            continue
        raise InputError(f"{who}: blocking defect {j} must be a non-empty text, or "
                         '{"defect": "<what is wrong>", "fix": "<optional>"} with no other fields')
    return texts


def read_roster(raw):
    if not isinstance(raw, list) or not raw:
        raise InputError("roster is required: every family of the step 0 inventory for this version that "
                         "can score this kind of item, "
                         'each as {"family": "<id>", "role": "maker" | "scorer" | "out"}')
    roster, notes = {}, []
    for i, e in enumerate(raw, 1):
        who = f"roster entry {i}"
        if not isinstance(e, dict):
            raise InputError(f"{who}: must be an object")
        fam = family_id(e.get("family"), who)
        who = f"{who} ({fam})"
        if fam == UNKNOWN:
            raise InputError(f"{who}: an AI whose company is hidden cannot be on the roster; "
                             "enter what it found in open_defects as off-roster-review")
        role = e.get("role")
        if role not in ROLES:
            raise InputError(f'{who}: role must be "maker", "scorer" or "out"')
        allowed = {"family", "role", "company_check"} | ({"cause", "checked"} if role == "out" else set())
        required = ("cause", "checked") if role == "out" else ()
        if fam.startswith(OTHER_PREFIX):
            required += ("company_check",)
        exact_keys(e, allowed, who, required=required)
        if "company_check" in e:
            notes.append(f"{fam}: company check: {note(e['company_check'], who, 'company_check')}")
        if role == "out":
            cause = e["cause"]
            if not isinstance(cause, str) or cause not in CAUSES:
                raise InputError(f"{who}: a family is out only for one of these causes: "
                                 + ", ".join(f'"{c}"' for c in CAUSES) + "; any other cause value is refused "
                                 "and the family scores (the script cannot judge whether the checked note is "
                                 "true: that is the chair's check)")
            notes.append(f"out: {fam} ({CAUSES[cause]}; checked: {note(e['checked'], who, 'checked')})")
        if fam in roster:
            raise InputError(f"roster: {fam} is listed twice")
        roster[fam] = role
    makers = [f for f, r in roster.items() if r == "maker"]
    if len(makers) != 1:
        raise InputError("roster must have exactly one maker: the family that made what is gated "
                         "(for a merge, the family that merged it)")
    return roster, makers[0], notes


def read_void(raw, roster, notes):
    if not isinstance(raw, list):
        raise InputError("void_scores must be a list of family ids")
    void = set()
    for f in raw:
        family_id(f, "void_scores")
        if f not in roster:
            raise InputError(f"void_scores: {f} is not in the roster")
        if roster[f] == "out":
            raise InputError(f"void_scores: {f} sent a score for this version, so it is not out for it; "
                             "make it a scorer and get a blind score")
        if roster[f] == "maker":
            raise InputError(f"void_scores: {f} is the maker; its own score is a self-score and is discarded. "
                             "Put any blocking defect it raised in open_defects as same-family-review")
        if f in void:
            raise InputError(f"void_scores: {f} is listed twice")
        void.add(f)
        notes.append(f"{f}: a score that was not blind or came back cut was set aside (kept in the run log, not counted)")
    return void


def read_open(raw, roster, maker, void):
    if not isinstance(raw, list):
        raise InputError("open_defects must be a list")
    open_defects = {}
    for i, d in enumerate(raw, 1):
        who = f"open defect {i}"
        exact_keys(d, OPEN_KEYS, who, required=("id", "from", "source", "defect"))
        did = name(d["id"], who, "id")
        if did in open_defects:
            raise InputError(f"{who}: id {did} is used twice")
        src = family_id(d["from"], f"{who} from")
        if d["source"] not in SOURCES:
            raise InputError(f'{who}: source must be one of: ' + ", ".join(SOURCES))
        if d["source"] == "earlier-version":
            pass  # any family; the closing note tells the chair to check that it is not from this version
        elif d["source"] == "fix-check":
            if src in (maker, UNKNOWN):
                raise InputError(f"{who}: a fix check comes from a named family other than the maker, not {src}")
        elif d["source"] == "off-roster-review":
            if src in roster:
                raise InputError(f"{who}: {src} is in the roster, so this is not an off-roster review; a scorer "
                                 "lists a defect in its own blocking_defects, the maker's family uses "
                                 "same-family-review")
        elif src not in roster:
            raise InputError(f"{who}: from {src} is not in the roster")
        if d["source"] == "same-family-review" and src != maker:
            raise InputError(f"{who}: a same-family review comes from the maker's family ({maker}), not {src}")
        if d["source"] == "non-blind-score" and src not in void:
            raise InputError(f"{who}: from {src} is not in void_scores; list there the family whose non-blind "
                             "score raised it")
        check_defects([{k: d[k] for k in ("defect", "fix") if k in d}], who)
        open_defects[did] = (src, d["source"])
    return open_defects


def read_scorer(i, s, ctx):
    """Check one scorer entry; return (family, is_rescore, parsed entry)."""
    who = f"scorer {i}"
    if not isinstance(s, dict):
        raise InputError(f"{who}: must be an object")
    fam = family_id(s.get("family"), who)
    who = f"scorer {i} ({fam})"
    exact_keys(s, SCORER_KEYS, who, required=SCORER_REQUIRED)
    role = ctx["roster"].get(fam)
    if role is None:
        raise InputError(f"{who}: not in the roster; every family is fixed at step 0")
    if role == "maker":
        raise InputError(f"{who}: the maker's own score is a self-score and is discarded; do not enter it. "
                         "Put any blocking defect from it in open_defects as same-family-review")
    if role == "out":
        raise InputError(f"{who}: this family is out in the roster but sent a score for this version; "
                         "a family that sent a score is not out for it")
    if s["blind"] is not True:
        raise InputError(f'{who}: only blind scores are entered. Leave this score out of the file, keep it in '
                         'the run log, add the family to "void_scores", and copy any blocking defect it '
                         'raised into "open_defects" with source "non-blind-score"')
    if s["candidate"] != ctx["candidate"]:
        raise InputError(f"{who}: candidate must be {ctx['candidate']!r}, the version this file gates; "
                         "scores for another version belong in that version's own file")
    if "rescore" in s and s["rescore"] is not True:
        raise InputError(f'{who}: "rescore" is either true or left out')
    cw, cvals = weighted(s["scores"], ctx["weights"], who, "common")
    tw, tvals = weighted(s["task_scores"], ctx["task_weights"], who, "task")
    defects = check_defects(s["blocking_defects"], who)
    reported = s["gates"]
    if not isinstance(reported, dict):
        raise InputError(f'{who}: gates must be an object of gate name to "pass" or "fail"')
    for g, v in reported.items():
        name(g, who, "gate name")
        if g not in ctx["gates"]:
            raise InputError(f"{who}: gate {g!r} is not in required_gates; a concern outside the rubric is "
                             "a blocking defect or a note")
        if v not in ("pass", "fail"):
            raise InputError(f'{who}: gate {g!r} must be "pass" or "fail", not {v!r}')
    checked = s.get("open_defects_checked", {})
    if not isinstance(checked, dict):
        raise InputError(f'{who}: open_defects_checked must be an object of open defect id to "fixed" or "refuted"')
    for did, verdict in checked.items():
        if did not in ctx["open"]:
            raise InputError(f"{who}: open_defects_checked names {did!r}, which is not an open defect id")
        if verdict not in VERDICTS:
            raise InputError(f'{who}: open defect {did} must be "fixed" or "refuted"; if it is still there, '
                             "list it in your own blocking_defects")
    for key, total in (("weighted", cw), ("task_weighted", tw)):
        if key in s and abs(number(s[key], f"{who} {key}", 0, 10) - total) > Fraction(1, 100):
            ctx["notes"].append(f"{who}: its own {key} {s[key]} differs from the recomputed {show(total)}; "
                                "the recomputed total counts")
    for key in ("strength", "biggest_failure_risk", "unverified"):
        if key in s and not (isinstance(s[key], str)
                             or (isinstance(s[key], list) and all(isinstance(v, str) for v in s[key]))):
            raise InputError(f"{who}: {key} must be text or a list of text lines")
    return fam, s.get("rescore") is True, dict(who=who, cw=cw, tw=tw, cvals=cvals, tvals=tvals,
                                                 defects=defects, gates=reported, checked=checked)


def evaluate(data):
    if not isinstance(data, dict):
        raise InputError("the file must hold one JSON object")
    old = sorted(set(data) & OLD_KEYS)
    if old:
        raise InputError(f"{', '.join(old)}: this is the 0.5 format. From 0.6 the families are one "
                         '"roster" list (see references/scorecard.md)')
    exact_keys(data, TOP_KEYS, "scores file", required=TOP_REQUIRED)
    if data["tier"] != "L":
        raise InputError('tier must be "L"; the gate applies to L jobs only '
                         "(M needs zero blocking defects, S no scoring)")
    candidate = name(data["candidate"], "candidate")

    raw_weights = data["weights"]
    if not isinstance(raw_weights, dict) or set(raw_weights) != set(COMMON_WEIGHTS):
        raise InputError(f"weights must be the five common items unchanged: {COMMON_WEIGHTS}")
    weights = check_weights(raw_weights, "weights", 5, 5)
    if any(weights[k] != COMMON_WEIGHTS[k] for k in COMMON_WEIGHTS):
        raise InputError(f"weights must be the five common items unchanged: {COMMON_WEIGHTS}")
    task_weights = check_weights(data["task_weights"], "task_weights", 1, 3)
    if set(task_weights) & set(COMMON_WEIGHTS):
        raise InputError("task_weights: a task item cannot reuse a common item name")

    gates = data["required_gates"]
    if not isinstance(gates, list) or not gates:
        raise InputError("required_gates must be a non-empty list of gate names from the final rubric")
    for g in gates:
        name(g, "required_gates", "gate name")
    if len(set(gates)) != len(gates):
        raise InputError("required_gates lists the same gate twice")

    roster, maker, notes = read_roster(data["roster"])
    must_score = sorted(f for f, r in roster.items() if r == "scorer")
    void = read_void(data.get("void_scores", []), roster, notes)
    open_defects = read_open(data.get("open_defects", []), roster, maker, void)

    scorers = data["scorers"]
    if not isinstance(scorers, list):
        raise InputError("scorers must be a list")
    ctx = dict(roster=roster, candidate=candidate, weights=weights, task_weights=task_weights,
               gates=gates, open=open_defects, notes=notes)
    first, second = {}, {}
    for i, s in enumerate(scorers, 1):
        fam, is_rescore, entry = read_scorer(i, s, ctx)
        slot = second if is_rescore else first
        if fam in slot:
            raise InputError(f"{entry['who']}: a second {'rescore' if is_rescore else 'entry'} for this version; "
                             "enter each family once, plus at most one allowed rescore")
        slot[fam] = entry

    if second:
        dc = note(data.get("deciding_check"), "deciding_check", "deciding_check")
        for fam, e in second.items():
            if fam not in first:
                raise InputError(f"{e['who']}: a rescore needs the family's first blind entry in the file too")

        def apart(a, b):
            return any(abs(first[a][k] - first[b][k]) > RESCORE_GAP for k in ("cw", "tw"))
        # The one allowed rescore belongs to one pair of families whose first totals differ by more
        # than 2. Either or both of that pair may rescore; no other family may.
        rescored = sorted(second)
        if len(rescored) > 2:
            raise InputError(f"{len(rescored)} families rescored; the one allowed rescore is for the two families "
                             "whose first totals differ by more than 2 (one or both of them)")
        if len(rescored) == 2 and not apart(*rescored):
            raise InputError(f"{rescored[0]} and {rescored[1]} both rescored, but their own first totals do not "
                             "differ by more than 2; only the two families that disagree with each other may "
                             "both rescore")
        if len(rescored) == 1 and not any(apart(rescored[0], g) for g in first if g != rescored[0]):
            e = second[rescored[0]]
            raise InputError(f"{e['who']}: a rescore is allowed only when this family's first common or task "
                             "total differs from another family's by more than 2")
        for fam, e in second.items():
            notes.append(f"{first[fam]['who']}: first score, replaced by the allowed rescore "
                         f"(deciding check: {dc})")
            dropped = [d for d in first[fam]["defects"] if d not in e["defects"]]
            if dropped:
                notes.append(f"{e['who']}: the rescore no longer lists {len(dropped)} blocking defect(s) that this "
                             "family's first entry listed (" + "; ".join(repr(d[:80]) for d in dropped)
                             + "); the chair checks that each was fixed or refuted and records it in the run log")
    elif "deciding_check" in data:
        raise InputError('deciding_check is only for the one allowed rescore; no entry says "rescore": true')

    counted = {fam: second.get(fam, e) for fam, e in first.items()}
    reasons = []
    for fam in sorted(counted):
        e = counted[fam]
        who = e["who"]
        for g in gates:
            if g not in e["gates"]:
                reasons.append(f"{who}: gate '{g}' not reported")
            elif e["gates"][g] != "pass":
                reasons.append(f"{who}: gate '{g}' = fail")
        if e["cw"] < PASS_SCORE:
            reasons.append(below(f"{who}: common weighted", e["cw"], PASS_SCORE))
        if e["tw"] < PASS_SCORE:
            reasons.append(below(f"{who}: task weighted", e["tw"], PASS_SCORE))
        for k, v in list(e["cvals"].items()) + [(f"task:{k}", v) for k, v in e["tvals"].items()]:
            if v < ITEM_FLOOR:
                reasons.append(below(f"{who}: item '{k}' =", v, ITEM_FLOOR))
        if e["defects"]:
            reasons.append(f"{who}: {len(e['defects'])} blocking defect(s)")

    for fam in must_score:
        if fam not in counted:
            if fam in void:
                reasons.append(f"scorer family '{fam}' has only a score that was not blind; it must score "
                               "this version again, blind")
            else:
                reasons.append(f"scorer family '{fam}' has no blind score for this version")
    if not must_score:
        reasons.append("no other family is left to score; an L result cannot pass "
                       "(deliver it as a reference draft)")
    for did, (src, source) in open_defects.items():
        by = sorted(f for f, e in counted.items() if did in e["checked"])
        if by:
            notes.append(f"open defect {did} ({source} from {src}): "
                         + ", ".join(f"{counted[f]['checked'][did]} per {f}" for f in by))
        else:
            reasons.append(f"open defect {did} ({source} from {src}) has not been checked by a counted "
                           "blind scorer of this version")

    commons = [e["cw"] for e in counted.values()]
    tasks = [e["tw"] for e in counted.values()]
    if not second:
        for label, vals in (("common", commons), ("task", tasks)):
            if len(vals) > 1 and max(vals) - min(vals) > RESCORE_GAP:
                notes.append(f"{label} totals differ by more than 2: the method allows one deciding check "
                             "and one rescore of this version")
    if len(must_score) == 1:
        notes.append("label the result 'single-family scoring'")
    notes.append(NOT_CHECKED)

    return {
        "pass": not reasons,
        "lowest_common": min(commons) if commons else None,
        "lowest_task": min(tasks) if tasks else None,
        "valid_scorers": len(counted),
        "candidate": candidate,
        "other_families": sorted(counted),
        "single_family": len(must_score) == 1,
        "reasons": reasons,
        "notes": notes,
    }


def digits_for(v):
    """Enough precision to write v exactly: every value here is a finite decimal (2s and 5s only)."""
    return len(str(abs(v.numerator))) + 4 * len(str(v.denominator)) + 10


def show(v):
    """Exact value as a plain decimal: two decimals when that is exact, otherwise every digit
    (never exponent notation such as 1E+2)."""
    with localcontext() as ctx:
        ctx.prec = digits_for(v)
        d = Decimal(v.numerator) / Decimal(v.denominator)
        two = d.quantize(Decimal("0.01"))
        return f"{two}" if Fraction(two) == v else format(d.normalize(), "f")


def below(prefix, v, limit):
    text = show(v)
    if Fraction(Decimal(text)) >= limit:
        return f"{prefix} just below {limit} (exact value is under it)"
    return f"{prefix} {text} < {limit}"


def fmt(v):
    """Two decimals, rounded down, so a total below 8 never prints as 8.00."""
    if v is None:
        return "n/a"
    with localcontext() as ctx:
        ctx.prec = digits_for(v)
        d = Decimal(v.numerator) / Decimal(v.denominator)
        shown = d.quantize(Decimal("0.01"), rounding="ROUND_FLOOR")
    if Fraction(shown) > v:
        shown -= Decimal("0.01")
    return f"{shown}"


def parse_int(text):
    if len(text.lstrip("-")) > 15:
        raise InputError(f"number {text[:20]}... is out of range")
    return int(text)


def no_duplicates(pairs):
    seen = {}
    for k, v in pairs:
        if k in seen:
            raise InputError(f"duplicate key {k!r} in the scores file")
        seen[k] = v
    return seen


def reject_constant(word):
    raise InputError(f"{word} is not a number")


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__)
        return 2
    try:
        with open(argv[0], encoding="utf-8-sig") as fh:
            data = json.load(fh, parse_float=Decimal, parse_int=parse_int,
                             object_pairs_hook=no_duplicates, parse_constant=reject_constant)
        try:
            json.dumps(data, ensure_ascii=False, default=str).encode("utf-8")
        except UnicodeEncodeError:
            raise InputError("the file holds a broken character (a lone surrogate)")
        result = evaluate(data)
    except (OSError, ValueError, InvalidOperation, ArithmeticError, RecursionError) as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2
    print("PASS" if result["pass"] else "FAIL",
          f"(lowest common: {fmt(result['lowest_common'])}, lowest task: {fmt(result['lowest_task'])},",
          f"other families: {len(result['other_families'])}, candidate: {result['candidate']})")
    for r in result["reasons"]:
        print(" -", r)
    for n in result["notes"]:
        print(" note:", n)
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
