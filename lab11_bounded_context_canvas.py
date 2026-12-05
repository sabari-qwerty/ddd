"""
LAB 11 - Bounded Context Canvas: build a reviewer that catches weak canvases
============================================================================
READ FIRST (in the reader, section "DDD Crew"):
            ddd-crew/bounded-context-canvas  -> "Section Definitions" (all of it)
            ddd-crew/core-domain-charts      -> "Suggestions for Measuring Complexity and Differentiation"
            ddd-crew/domain-message-flow-modelling -> "How to Use" (command / query / event)

A canvas is a dict, the same shape as the repo's YAML version (tools/yaml-version), e.g.:
    {"name": "Payments",
     "purpose": "Collect money from customers ...",
     "strategic_classification": {"domain": "supporting", "business_model": ["revenue"],
                                  "evolution": "product"},
     "inbound_communication":  [{"collaborator": "Checkout", "type": "bounded context",
                                 "relationship": "customer/supplier",
                                 "messages": [{"type": "command", "name": "Authorize Payment"}]}],
     "outbound_communication": [...same shape...],
     "ubiquitous_language": [{"term": "Capture", "definition": "Transfer of ..."}],
     "business_decisions": ["Payments are captured only when the order ships."],
     "assumptions": [...], "verification_metrics": [...], "open_questions": [...]}

PART A - review_canvas(canvas) -> sorted list of problem CODES (empty list = good canvas)
  NO_NAME            name missing or blank
  NO_PURPOSE         purpose missing or blank
  TECH_PURPOSE       purpose uses a technical word (see TECH_WORDS, whole word, any case).
                     "No technical details here." - the repo
  BAD_CLASSIFICATION domain / business_model / evolution value not in the allowed lists below
                     (each may be one string or a list of strings; missing = fine)
  BAD_MESSAGE_TYPE   a message type that is not command, query or event
  EVENT_NOT_PAST     an event whose LAST word does not end in "ed" (except words in IRREGULAR_PAST)
  NO_LANGUAGE        no ubiquitous_language terms at all
  EMPTY_DEFINITION   a ubiquitous_language term with a blank definition
  NO_DECISIONS       no business_decisions at all
  BRAIN_CONTEXT      more than 5 different inbound collaborators send COMMANDS to it
                     (model-traits worksheet: "Brain Context (likely anti-pattern)")
  Each code appears at most once, even if the problem happens many times.

PART B - core_domain_chart(complexity, differentiation) -> "core" | "supporting" | "generic"
  Both are scores 1..10 (outside -> DomainError). The chart, simplified:
    differentiation >= 6 and complexity >= 6  -> "core"
    differentiation <= 3                      -> "generic"
    everything else                           -> "supporting"
  The interesting case (repo: core-domain-charts/examples/first-to-market-core.md):
    differentiation >= 6 but complexity < 6   -> "supporting"   (easy to copy - the edge won't last)

RUN:   python3 lab11_bounded_context_canvas.py
"""
from checker import check, raises, report


class DomainError(Exception):
    pass


TECH_WORDS = {"database", "db", "sql", "api", "rest", "kafka", "microservice", "json", "http", "table"}
IRREGULAR_PAST = {"sent", "paid", "sold", "built", "made", "held", "lost", "won", "taken", "given", "done"}
DOMAIN = {"core", "supporting", "generic", "other"}
BUSINESS_MODEL = {"revenue", "engagement", "compliance", "cost reduction"}
EVOLUTION = {"genesis", "custom built", "product", "commodity"}
MESSAGE_TYPES = {"command", "query", "event"}


# === YOUR CODE START ===
def review_canvas(canvas):
    raise NotImplementedError


def core_domain_chart(complexity, differentiation):
    raise NotImplementedError
# === YOUR CODE END ===


def good():
    """The repo's own Payments example (tools/yaml-version/examples/payments.yaml), shortened."""
    return {
        "name": "Payments",
        "purpose": "Collect money from customers for their orders using the payment method they prefer.",
        "strategic_classification": {"domain": "supporting", "business_model": ["revenue", "compliance"],
                                     "evolution": "product"},
        "inbound_communication": [
            {"collaborator": "Checkout", "type": "bounded context", "relationship": "customer/supplier",
             "messages": [{"type": "command", "name": "Authorize Payment"},
                          {"type": "query", "name": "Available Payment Methods"}]},
            {"collaborator": "Payment Service Provider", "type": "external system",
             "relationship": "anticorruption layer",
             "messages": [{"type": "event", "name": "Payment Captured"},
                          {"type": "event", "name": "Refund Settled"}]}],
        "outbound_communication": [
            {"collaborator": "Order Fulfilment", "type": "bounded context",
             "messages": [{"type": "event", "name": "Order Paid"}]}],
        "ubiquitous_language": [{"term": "Capture",
                                 "definition": "Transfer of previously authorized funds to the merchant."}],
        "business_decisions": ["Payments are captured only when the order ships."],
    }


@check("A: the repo's Payments example has no problems")
def _():
    assert review_canvas(good()) == [], review_canvas(good())

@check("A: NO_NAME / NO_PURPOSE / NO_LANGUAGE / NO_DECISIONS on an almost empty canvas")
def _():
    assert review_canvas({"name": "  "}) == ["NO_DECISIONS", "NO_LANGUAGE", "NO_NAME", "NO_PURPOSE"], \
        review_canvas({"name": "  "})

@check("A: TECH_PURPOSE - whole words, any case")
def _():
    c = good(); c["purpose"] = "Stores payments in a Kafka topic and a SQL table."
    assert review_canvas(c) == ["TECH_PURPOSE"], review_canvas(c)
    c["purpose"] = "Helps customers pay; capital letters and rapid restocking are fine."  # 'api','rest' inside words
    assert review_canvas(c) == [], review_canvas(c)

@check("A: BAD_CLASSIFICATION - string or list, missing is fine")
def _():
    c = good(); c["strategic_classification"] = {"domain": "very core"}
    assert review_canvas(c) == ["BAD_CLASSIFICATION"]
    c["strategic_classification"] = {"business_model": ["revenue", "fun"]}
    assert review_canvas(c) == ["BAD_CLASSIFICATION"]
    c["strategic_classification"] = {"evolution": "custom built"}
    assert review_canvas(c) == []
    del c["strategic_classification"]
    assert review_canvas(c) == []

@check("A: BAD_MESSAGE_TYPE and EVENT_NOT_PAST (inbound AND outbound)")
def _():
    c = good()
    c["outbound_communication"][0]["messages"] = [{"type": "event", "name": "Pay Order"},
                                                  {"type": "event", "name": "Invoice Sent"},
                                                  {"type": "request", "name": "Get Fees"}]
    assert review_canvas(c) == ["BAD_MESSAGE_TYPE", "EVENT_NOT_PAST"], review_canvas(c)

@check("A: EMPTY_DEFINITION, each code only once")
def _():
    c = good(); c["ubiquitous_language"] = [{"term": "Capture", "definition": " "},
                                            {"term": "Chargeback", "definition": ""}]
    assert review_canvas(c) == ["EMPTY_DEFINITION"], review_canvas(c)

@check("A: BRAIN_CONTEXT - more than 5 different collaborators send commands")
def _():
    c = good()
    c["inbound_communication"] = [
        {"collaborator": f"Ctx{i}", "type": "bounded context",
         "messages": [{"type": "command", "name": "Decide Something"}]} for i in range(6)]
    assert review_canvas(c) == ["BRAIN_CONTEXT"], review_canvas(c)
    c["inbound_communication"] = c["inbound_communication"][:5] + [
        {"collaborator": "Ctx0", "type": "bounded context",                 # same collaborator again
         "messages": [{"type": "command", "name": "Decide Again"}]},
        {"collaborator": "Ctx9", "type": "bounded context",                 # only a query
         "messages": [{"type": "query", "name": "Read Something"}]}]
    assert review_canvas(c) == [], review_canvas(c)

@check("B: core / supporting / generic, and the first-to-market trap")
def _():
    assert core_domain_chart(8, 9) == "core"
    assert core_domain_chart(9, 2) == "generic"
    assert core_domain_chart(5, 5) == "supporting"
    assert core_domain_chart(2, 9) == "supporting"
    raises(DomainError, core_domain_chart, 0, 5)
    raises(DomainError, core_domain_chart, 5, 11)


report("LAB 11 - Bounded Context Canvas")

# THINK:
# 1. Your reviewer can catch "Pay Order" as an event. What important canvas mistake can a
#    program NEVER catch? (Hint: read "Assumptions" and "Open Questions" in the repo.)
# 2. First-to-market core: music catalogues were core, then discovery became core.
#    Name one part of a product you know that WAS core and is now generic.
# 3. Fill a real canvas (all sections) for ONE context of your own work, as a Python dict,
#    and run review_canvas on it. Which codes did you get? Were they right?
# 4. Model-traits worksheet: is your context an Execution, Analysis, Gateway, or Bubble context?
