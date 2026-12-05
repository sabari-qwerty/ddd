"""
LAB 09 - Context Map: who can break whose model?
================================================
READ FIRST (in the reader, section "DDD Crew"):
            ddd-crew/context-mapping       -> "Team Relationships" + "Context Map Patterns"
            ddd-crew/context-mapping-quiz  (the questions to ask about each pattern)

THE STORY
---------
An online shop has these bounded contexts:
  Catalog, Sales, Payments, Shipping, Reporting, a legacy ERP (a Big Ball of Mud),
  and an external Payment Provider.
The architect asks you: "If the ERP model changes, whose MODEL changes with it?"
You answer with code, not with a drawing.

THE RULES (from the context-mapping repo, turned into code)
  R1  Upstream / downstream: relate(up, down, up_patterns, down_pattern)
        up_patterns   : a set, may contain "OHS" (Open-host Service) and/or "PL" (Published Language)
        down_pattern  : None, "ACL" (Anticorruption Layer) or "CF" (Conformist)
      Wrong side (e.g. "ACL" in up_patterns, "OHS" as down_pattern) or unknown code -> DomainError.
  R2  Mutual: mutual(a, b, pattern) with pattern "SK" (Shared Kernel) or "P" (Partnership).
  R3  separate_ways(a, b): these two may NOT have any other relation. Relating them in any way
      before or after -> DomainError.
  R4  Unknown context name, or a context related to itself -> DomainError.
  R5  mark_big_ball_of_mud(name) marks a context as a Big Ball of Mud.

  Does the UPSTREAM MODEL leak into the downstream model?
  L1  down_pattern "ACL"          -> NO leak. The ACL translates. Propagation stops here.
  L2  upstream offers "PL"        -> NO leak. Downstream gets the published language,
                                     not the internal model (even if it is a Conformist).
  L3  down_pattern "CF"           -> leak (unless L2).
  L4  no pattern on either side   -> leak (downstream uses whatever it gets).
  L5  Shared Kernel               -> leak, BOTH directions.
  L6  Partnership                 -> NO leak (teams coordinate; models stay separate).
  L7  Leaks are transitive: if A leaks into B and B leaks into C, then A leaks into C.

YOUR TASK - class ContextMap
  add_context(name)
  relate(up, down, up_patterns=frozenset(), down_pattern=None)
  mutual(a, b, pattern)
  separate_ways(a, b)
  mark_big_ball_of_mud(name)
  model_leaks_to(name)   -> set of context names whose model is influenced by `name` (never itself)
  warnings()             -> sorted list of strings "<mud> leaks into <ctx>" for every Big Ball of Mud

RUN:   python3 lab09_context_map.py
"""
from checker import check, raises, report


class DomainError(Exception):
    pass


# === YOUR CODE START ===
class ContextMap:
    def __init__(self):
        raise NotImplementedError
# === YOUR CODE END ===


def shop():
    m = ContextMap()
    for c in ["Catalog", "Sales", "Payments", "Shipping", "Reporting", "ERP", "Provider"]:
        m.add_context(c)
    return m


@check("R4: unknown context or self-relation is rejected")
def _():
    m = shop()
    raises(DomainError, m.relate, "Sales", "Nowhere")
    raises(DomainError, m.relate, "Sales", "Sales")
    raises(DomainError, m.mutual, "Ghost", "Sales", "SK")

@check("R1: a pattern on the wrong side (or an unknown code) is rejected")
def _():
    m = shop()
    raises(DomainError, m.relate, "Catalog", "Sales", {"ACL"})
    raises(DomainError, m.relate, "Catalog", "Sales", frozenset(), "OHS")
    raises(DomainError, m.relate, "Catalog", "Sales", frozenset(), "XYZ")
    raises(DomainError, m.mutual, "Catalog", "Sales", "ACL")
    m.relate("Catalog", "Sales", {"OHS", "PL"}, "CF")      # this one is fine

@check("L3/L4: a conformist or a plain downstream gets the model")
def _():
    m = shop()
    m.relate("Catalog", "Sales", frozenset(), "CF")
    m.relate("Catalog", "Shipping")
    assert m.model_leaks_to("Catalog") == {"Sales", "Shipping"}, m.model_leaks_to("Catalog")
    assert m.model_leaks_to("Sales") == set()

@check("L1: an ACL stops the leak (and stops the chain)")
def _():
    m = shop()
    m.relate("Provider", "Payments", {"OHS"}, "ACL")
    m.relate("Payments", "Reporting")
    assert m.model_leaks_to("Provider") == set()
    assert m.model_leaks_to("Payments") == {"Reporting"}

@check("L2: a Published Language protects even a Conformist")
def _():
    m = shop()
    m.relate("Sales", "Shipping", {"PL"}, "CF")
    m.relate("Sales", "Reporting", {"OHS"}, "CF")           # OHS alone is NOT a PL
    assert m.model_leaks_to("Sales") == {"Reporting"}

@check("L5/L6: Shared Kernel leaks both ways, Partnership does not")
def _():
    m = shop()
    m.mutual("Sales", "Payments", "SK")
    m.mutual("Sales", "Shipping", "P")
    assert m.model_leaks_to("Sales") == {"Payments"}
    assert m.model_leaks_to("Payments") == {"Sales"}

@check("L7: leaks are transitive (and cycles do not hang)")
def _():
    m = shop()
    m.relate("ERP", "Catalog", frozenset(), "CF")
    m.relate("Catalog", "Sales")
    m.mutual("Sales", "Payments", "SK")
    assert m.model_leaks_to("ERP") == {"Catalog", "Sales", "Payments"}
    assert m.model_leaks_to("Payments") == {"Sales"}       # never contains itself

@check("R3: Separate Ways means no relation at all, in any order")
def _():
    m = shop()
    m.separate_ways("Reporting", "Shipping")
    raises(DomainError, m.relate, "Shipping", "Reporting")
    raises(DomainError, m.mutual, "Reporting", "Shipping", "P")
    m2 = shop()
    m2.relate("Shipping", "Reporting")
    raises(DomainError, m2.separate_ways, "Reporting", "Shipping")

@check("R5: warnings show where a Big Ball of Mud spreads")
def _():
    m = shop()
    m.mark_big_ball_of_mud("ERP")
    m.relate("ERP", "Catalog", frozenset(), "CF")
    m.relate("Catalog", "Sales")
    m.relate("ERP", "Payments", frozenset(), "ACL")
    assert m.warnings() == ["ERP leaks into Catalog", "ERP leaks into Sales"], m.warnings()


report("LAB 09 - Context Map")

# THINK:
# 1. In the last check, Payments is safe because of an ACL. What does the Payments team
#    PAY for that safety? (context-mapping -> "Anticorruption Layer")
# 2. Rule L2 says a Published Language protects a Conformist. Find one real Published Language
#    you have used (the repo names iCalendar and vCard). Why does it protect you?
# 3. Context-mapping-quiz step 3: for "Conformist", when is it a GOOD choice, and when is it
#    a WARNING SIGN? Give one example of each.
# 4. Your code treats Partnership as "no leak". Do you agree? What CAN leak in a partnership?
