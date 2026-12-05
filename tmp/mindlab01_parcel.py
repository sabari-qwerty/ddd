"""
MIND LAB 01 - Parcel Delivery  (tests your THINKING, not only your code)
========================================================================
This lab has 5 GATES. Each gate opens only when the one before it passes.
You cannot jump to code. That is on purpose: you train the process.

    GATE 1  RULES    - turn the story into rules (in your own words)
    GATE 2  C  - guess how many moves are forbidden, before you look closer
    GATE 3  TABLE    - fill every state x action cell
    GATE 4  CODE     - write the Parcel class; hidden attacks probe EVERY cell
    GATE 5  ATTACK   - write your own tests that catch 4 broken versions of your code
    (+ CLEAN CHECK)  - copy-paste messages, `${`, TODOs, wrong defaults

RUN after every change:   python3 mindlab01_parcel.py
The answers are NOT in this file (they are stored as hashes). Think, don't search.

THE STORY  (from Reza, operations lead at a delivery company)
---------
  "When a shop books a delivery, the parcel is CREATED.
   A courier PICKS IT UP - we must know which courier - and it is IN TRANSIT.
   At the door, the courier either DELIVERS it - the receiver must sign with
   their name - or the attempt FAILS, and the courier must write why
   ('nobody home', 'wrong address'...).
   After a failed attempt, the courier can try again: deliver or fail again.
   On the THIRD failed attempt, we give up and the parcel is RETURNED to the shop.
   The shop can CANCEL a parcel, with a reason, but ONLY before pickup.
   Once a parcel is delivered, returned or cancelled, the story is over.
   Nothing can happen to it anymore."

STATES:   CREATED, IN_TRANSIT, FAILED_ATTEMPT, DELIVERED, RETURNED, CANCELLED
ACTIONS:  pick_up(courier), deliver(signed_by), fail_attempt(reason), cancel(reason)
"""
import ast
import hashlib
import inspect
import sys


class DomainError(Exception):
    pass


# ---------------------------------------------------------------------------
# GATE 1 - RULES
# Write the rules hidden in the story, one per line, in YOUR words.
# Write at least 7. Name the state(s) or the number in each rule.
# Example style:  "Only a CREATED parcel can be picked up"
# ---------------------------------------------------------------------------
RULES = ["parcel booked the parcel was created",
"if courier devliverds, must need sign with",
"if courier not devlovary, need peroper reson", 
"if courier try 3 time to devlover",
"the fourth time it will return to the book shop",
"shop can cancel a parcel with a reson but only befoer pickup",
"once the parcel was devloverd, returned or cancelled flow will end"
]

# ---------------------------------------------------------------------------
# GATE 2 - PREDICT (gut feeling first, do NOT fill the table yet)
# 6 states x 4 actions = 24 moves. How many of them are FORBIDDEN (DomainError)?
# You get 1 point for an exact guess, but the gate opens with any number.
# The point is to compare your gut with reality later.
# ---------------------------------------------------------------------------
MY_PREDICTION = None   # e.g. 12

# ---------------------------------------------------------------------------
# GATE 3 - TABLE
# For each cell write the NEW STATE, or "ERROR" if the move is forbidden.
# If the result DEPENDS on something, write all possible states joined by |
#     e.g. "IN_TRANSIT|DELIVERED"
# Assume valid arguments (a real courier name, a real reason, a real signature).
# ---------------------------------------------------------------------------
TABLE = {
    "CREATED":        {"pick_up": "?", "deliver": "?", "fail_attempt": "?", "cancel": "?"},
    "IN_TRANSIT":     {"pick_up": "?", "deliver": "?", "fail_attempt": "?", "cancel": "?"},
    "FAILED_ATTEMPT": {"pick_up": "?", "deliver": "?", "fail_attempt": "?", "cancel": "?"},
    "DELIVERED":      {"pick_up": "?", "deliver": "?", "fail_attempt": "?", "cancel": "?"},
    "RETURNED":       {"pick_up": "?", "deliver": "?", "fail_attempt": "?", "cancel": "?"},
    "CANCELLED":      {"pick_up": "?", "deliver": "?", "fail_attempt": "?", "cancel": "?"},
}

# ---------------------------------------------------------------------------
# GATE 4 - CODE
# Parcel(parcel_id)
#   attributes:  status, courier, signed_by, cancel_reason   (None until set)
#                failed_attempts  (int, starts at 0)
#                attempt_reasons  (list of the reasons, in order)
#   methods:     pick_up(courier), deliver(signed_by), fail_attempt(reason), cancel(reason)
#   empty / blank text argument -> DomainError
#   A REJECTED move must leave the parcel EXACTLY as it was.
# ---------------------------------------------------------------------------
# === YOUR CODE START ===
class Parcel:
    def __init__(self, parcel_id):
        raise NotImplementedError
# === YOUR CODE END ===

# ---------------------------------------------------------------------------
# GATE 5 - ATTACK
# Write tests that try to BREAK a parcel class. `P` is the class to test.
# Your function must PASS on your Parcel and FAIL (raise anything) on each of
# 4 secretly broken versions. Use `expect_error(fn, *args)` and `assert`.
# Think: "what would a lazy developer get wrong in this story?"
# ---------------------------------------------------------------------------
def my_attacks(P):
    raise NotImplementedError   # write your attacks here


# ===========================================================================
# Lab machinery below. You may read it; it contains no answers.
# ===========================================================================
STATES = ["CREATED", "IN_TRANSIT", "FAILED_ATTEMPT", "DELIVERED", "RETURNED", "CANCELLED"]
ACTIONS = ["pick_up", "deliver", "fail_attempt", "cancel"]
ARGS = {"pick_up": "Ali", "deliver": "Sara Ahmadi", "fail_attempt": "nobody home", "cancel": "shop closed"}
_KEY = {'CREATED|pick_up': '53b090da9ca88b6f', 'CREATED|deliver': '1a0cd21d053b2962', 'CREATED|fail_attempt': '53a947e712fe6f61', 'CREATED|cancel': '1a61aaae7b15d9c9', 'IN_TRANSIT|pick_up': 'b1491050e02ce627', 'IN_TRANSIT|deliver': 'cc676dee7fd65ac8', 'IN_TRANSIT|fail_attempt': 'ef74c6151c875d61', 'IN_TRANSIT|cancel': '2ca74528fcab02dc', 'FAILED_ATTEMPT|pick_up': 'a9c1c46a6d6ac3a7', 'FAILED_ATTEMPT|deliver': 'd43ccc5acf895913', 'FAILED_ATTEMPT|fail_attempt': '43cac8cffa678b6e', 'FAILED_ATTEMPT|cancel': '9be920ea5228195b', 'DELIVERED|pick_up': '08c94d8ee2204e57', 'DELIVERED|deliver': '2f8dfc60c41c273b', 'DELIVERED|fail_attempt': 'b6c644e4500614f9', 'DELIVERED|cancel': '3f85ad85ff1db4a6', 'RETURNED|pick_up': '73da9f1de0b5b812', 'RETURNED|deliver': '4e5faf4489817206', 'RETURNED|fail_attempt': 'fba6f3bfe48d218b', 'RETURNED|cancel': '6817f77c61106569', 'CANCELLED|pick_up': 'b6ff42cd143abf56', 'CANCELLED|deliver': 'cbc4e0369fb2f73c', 'CANCELLED|fail_attempt': 'c13b472dc2ae805b', 'CANCELLED|cancel': '22fe582cd391caba'}
_PRED = 'e004fabe'


def _norm(v):
    return "|".join(sorted(p.strip().upper() for p in str(v).split("|")))


def _ok(state, action, value):
    h = hashlib.sha256(f"ddd9|{state}|{action}|{_norm(value)}".encode()).hexdigest()[:16]
    return h == _KEY[f"{state}|{action}"]


def expect_error(fn, *args):
    """Use in my_attacks: assert that fn(*args) raises DomainError."""
    try:
        fn(*args)
    except DomainError:
        return
    raise AssertionError(f"{getattr(fn, '__name__', fn)}{args} did not raise DomainError")


def _reach(P, state):
    p = P("PCL-1")
    steps = {"CREATED": [], "IN_TRANSIT": [("pick_up",)], "FAILED_ATTEMPT": [("pick_up",), ("fail_attempt",)],
             "DELIVERED": [("pick_up",), ("deliver",)], "RETURNED": [("pick_up",)] + [("fail_attempt",)] * 3,
             "CANCELLED": [("cancel",)]}[state]
    for (a,) in steps:
        getattr(p, a)(ARGS[a])
    assert p.status == state, f"could not reach {state}: got {p.status} (your allowed moves are wrong)"
    return p


def _snap(p):
    return {k: (list(v) if isinstance(v, list) else v) for k, v in vars(p).items()}


def _outcome(P, state, action):
    p = _reach(P, state)
    before = _snap(p)
    try:
        getattr(p, action)(ARGS[action])
    except DomainError:
        if _snap(p) != before:
            return "DIRTY"
        return "ERROR"
    return p.status


def _bar(title):
    print(f"\n  {title}\n  " + "-" * len(title))


def _stop(msg):
    print(f"  ⏳ {msg}\n")
    sys.exit(1)


def gate1():
    _bar("GATE 1 - RULES")
    rules = [r for r in RULES if str(r).strip()]
    if len(rules) < 7:
        _stop(f"{len(rules)}/7 rules written. Read the story again, sentence by sentence.")
    text = " ".join(rules).lower()
    missing = []
    if not any(w in text for w in ("3", "three", "third")):
        missing.append("a NUMBER in the story")
    if not any(w in text for w in ("sign", "signature")):
        missing.append("what the receiver must give")
    if "before" not in text and "only" not in text:
        missing.append("a TIME limit on one action")
    if not any(w in text for w in ("over", "final", "nothing", "end", "no more", "anymore")):
        missing.append("what happens after the story ends")
    if missing:
        _stop("Your rules miss: " + "; ".join(missing) + ". (Hint is the topic, not the answer.)")
    print(f"  ✅ {len(rules)} rules. Keep them open while you work.")


def gate2():
    _bar("GATE 2 - PREDICT")
    if not isinstance(MY_PREDICTION, int):
        _stop("Set MY_PREDICTION to a number (your gut feeling).")
    print(f"  ✅ You predicted {MY_PREDICTION} forbidden moves. We will compare after Gate 3.")


def gate3():
    _bar("GATE 3 - TABLE")
    empty, wrong = [], []
    for s in STATES:
        for a in ACTIONS:
            v = TABLE.get(s, {}).get(a, "?")
            if str(v).strip() in ("", "?"):
                empty.append(f"{s}.{a}")
            elif not _ok(s, a, v):
                wrong.append(f"{s}.{a} = {v}")
    if empty:
        _stop(f"{len(empty)} cells still '?'. First empty: {empty[0]}")
    if wrong:
        print(f"  {24 - len(wrong)}/24 cells correct. Wrong cells (go back to the story and the rules):")
        for w in wrong:
            print(f"  ❌ {w}")
        print()
        sys.exit(1)
    real = sum(1 for s in STATES for a in ACTIONS if _norm(TABLE[s][a]) == "ERROR")
    exact = hashlib.sha256(f"p|{MY_PREDICTION}".encode()).hexdigest()[:8] == _PRED
    print(f"  ✅ 24/24. Forbidden moves: {real}. Your gut said {MY_PREDICTION}."
          + ("  Exact! +1 point." if exact else f"  Gap = {abs(real - MY_PREDICTION)}."))
    if not exact:
        print("     THINK: did you UNDER-estimate? Most people do. Forbidden moves are where bugs live.")


def gate4():
    _bar("GATE 4 - CODE (every cell is attacked)")
    fails = []
    for s in STATES:
        for a in ACTIONS:
            if (s, a) == ("FAILED_ATTEMPT", "fail_attempt"):
                continue
            try:
                got = _outcome(Parcel, s, a)
            except NotImplementedError:
                _stop("Parcel not written yet.")
            except Exception as e:
                fails.append(f"{s}.{a}: crashed with {type(e).__name__}: {e}")
                continue
            if got == "DIRTY":
                fails.append(f"{s}.{a}: raised DomainError but CHANGED the parcel first")
            elif not _ok(s, a, got):
                shown = "did nothing / no error" if got == s else f"-> {got}"
                fails.append(f"{s}.{a}: {shown}  (your TABLE says {TABLE[s][a]})")
    try:
        p = _reach(Parcel, "IN_TRANSIT")
        p.fail_attempt("nobody home"); p.fail_attempt("wrong address")
        assert p.status == "FAILED_ATTEMPT" and p.failed_attempts == 2, "2 failures: should still be FAILED_ATTEMPT, failed_attempts == 2"
        p.fail_attempt("nobody home")
        assert p.status == "RETURNED", "3rd failure should return the parcel"
        assert p.attempt_reasons == ["nobody home", "wrong address", "nobody home"], "attempt_reasons must keep every reason in order"
    except AssertionError as e:
        fails.append(f"3-attempt rule: {e}")
    except Exception as e:
        fails.append(f"3-attempt rule crashed: {type(e).__name__}: {e}")
    blank_cases = [("CREATED", "pick_up"), ("IN_TRANSIT", "deliver"), ("IN_TRANSIT", "fail_attempt"), ("CREATED", "cancel")]
    for s, a in blank_cases:
        for bad in ("", "   "):
            try:
                p = _reach(Parcel, s); before = _snap(p)
                try:
                    getattr(p, a)(bad)
                    fails.append(f"{a}({bad!r}) on {s}: accepted blank text")
                except DomainError:
                    if _snap(p) != before:
                        fails.append(f"{a}({bad!r}) on {s}: raised, but changed the parcel first (check FIRST, change SECOND)")
            except Exception as e:
                fails.append(f"{a}({bad!r}) on {s}: crashed {type(e).__name__}: {e}")
    try:
        p = Parcel("PCL-1")
        for attr, want in (("courier", None), ("signed_by", None), ("cancel_reason", None), ("failed_attempts", 0), ("attempt_reasons", [])):
            if getattr(p, attr) != want:
                fails.append(f"new parcel: {attr} should be {want!r}, got {getattr(p, attr)!r}")
        p.pick_up("Ali"); p.deliver("Sara")
        if (p.courier, p.signed_by) != ("Ali", "Sara"):
            fails.append("courier / signed_by not stored")
    except Exception as e:
        fails.append(f"attributes: {type(e).__name__}: {e}")
    if fails:
        for f in fails:
            print(f"  ❌ {f}")
        print(f"\n  {len(fails)} problem(s). Compare each one with your TABLE, not with the test.\n")
        sys.exit(1)
    print("  ✅ all 24 cells, the 3-attempt rule, blank-text rules and clean rejects pass.")


def _mutants():
    class SilentDeliver(Parcel):            # forgets one forbidden case, does nothing
        def deliver(self, signed_by):
            if self.status == "CANCELLED":
                return
            return super().deliver(signed_by)

    class DirtyReject(Parcel):              # changes state before checking
        def fail_attempt(self, reason):
            if not str(reason).strip():
                self.failed_attempts += 1
                raise DomainError("no reason")
            return super().fail_attempt(reason)

    class LateCancel(Parcel):               # allows cancel after pickup
        def cancel(self, reason):
            if self.status == "IN_TRANSIT" and str(reason).strip():
                self.status, self.cancel_reason = "CANCELLED", reason
                return
            return super().cancel(reason)

    class OffByOne(Parcel):                 # returns on the 2nd failure
        def fail_attempt(self, reason):
            super().fail_attempt(reason)
            if self.status == "FAILED_ATTEMPT" and self.failed_attempts == 2:
                self.status = "RETURNED"

    return [SilentDeliver, DirtyReject, LateCancel, OffByOne]


def gate5():
    _bar("GATE 5 - ATTACK (mutation testing)")
    try:
        my_attacks(Parcel)
    except NotImplementedError:
        _stop("Write my_attacks(P).")
    except Exception as e:
        _stop(f"Your attacks FAIL on your own correct Parcel: {type(e).__name__}: {e}")
    killed = 0
    for i, M in enumerate(_mutants(), 1):
        try:
            my_attacks(M)
            print(f"  \U0001f9df broken version #{i} SURVIVED. Your attacks did not notice it.")
        except Exception:
            killed += 1
            print(f"  \U0001f480 broken version #{i} caught.")
    if killed < 4:
        print(f"\n  {killed}/4 caught. Ask: 'what would a lazy developer get wrong in THIS story?'\n")
        sys.exit(1)
    print("  ✅ 4/4 broken versions caught.")


def clean():
    _bar("CLEAN CHECK")
    src = inspect.getsource(Parcel)
    msgs, notes = [], []
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Raise) and isinstance(node.exc, ast.Call) and node.exc.args:
            arg = node.exc.args[0]
            if isinstance(arg, ast.Constant):
                msgs.append(arg.value)
            elif isinstance(arg, ast.JoinedStr):
                msgs.append(ast.unparse(arg))
    dup = {m for m in msgs if msgs.count(m) > 1}
    if dup:
        notes.append(f"same error message copy-pasted: {sorted(dup)[0]!r}. Does each one say WHAT was refused?")
    if "${" in src:
        notes.append("`${` is JavaScript. In a Python f-string write {self.status}")
    if "TODO" in src:
        notes.append("leftover TODO comment")
    for n in notes:
        print(f"  ⚠️  {n}")
    if not notes:
        print("  ✅ clean.")
    return not notes


if __name__ == "__main__":
    gate1(); gate2(); gate3(); gate4(); gate5()
    ok = clean()
    print("\n  \U0001f389 MIND LAB 01 COMPLETE" + ("" if ok else " (fix the clean-check notes too)") + """

  THINK (send your answers to Claude):
  1. Which gate took you longest? What does that say about where your thinking is weak?
  2. Find the cell in your TABLE that needed '|'. What made it different from all others?
  3. Mutant #2 raised an error AND broke the parcel. Why is that worse than a crash?
  4. Reza adds: "a cancelled parcel can be RE-OPENED by the shop within 1 hour."
     Which cells of your table change? Which NEW thing must Parcel now remember?
""")
