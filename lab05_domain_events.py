"""
LAB 05 - Domain Events: record facts, react elsewhere
=====================================================
READ FIRST: roadmap/01-foundations.md -> "10. Domain Events"
            concepts/domain-events.md (sections 1-4, 6)

Events are FACTS in the PAST tense: OrderPlaced, not PlaceOrder.
The aggregate RECORDS them; something outside DISPATCHES them after saving.

YOUR TASK
  1. Make OrderPlaced a frozen dataclass with: order_id, customer_id, total_amount (Decimal)
  2. Order.place() records an OrderPlaced event (it does NOT send emails itself!)
  3. Order.pull_events() returns recorded events and CLEARS the list
  4. EventBus: subscribe(event_type, handler) and publish(event) calls every
     handler registered for that type (in order)
  5. A failed place() (empty order) records NO event

RUN:   python3 lab05_domain_events.py
"""
from dataclasses import dataclass
from decimal import Decimal
from checker import check, raises, report


class DomainError(Exception):
    pass


# === YOUR CODE START ===
class OrderPlaced:
    pass  # TODO make it a frozen dataclass


class Order:
    def __init__(self, order_id, customer_id):
        self.order_id = order_id
        self.customer_id = customer_id
        self.status = "DRAFT"
        self._total = Decimal("0")
        # TODO: a list for events

    def add_item(self, price: Decimal):
        if self.status != "DRAFT":
            raise DomainError("order is not a draft")
        self._total += Decimal(str(price))

    def place(self):
        raise NotImplementedError

    def pull_events(self):
        raise NotImplementedError


class EventBus:
    def subscribe(self, event_type, handler):
        raise NotImplementedError

    def publish(self, event):
        raise NotImplementedError
# === YOUR CODE END ===


@check("OrderPlaced is an immutable fact")
def _():
    e = OrderPlaced(order_id="o-1", customer_id="c-1", total_amount=Decimal("5"))
    raises(Exception, setattr, e, "order_id", "x")

@check("place() records OrderPlaced with the right data")
def _():
    o = Order("o-1", "c-9"); o.add_item("12.5"); o.place()
    evs = o.pull_events()
    assert evs == [OrderPlaced("o-1", "c-9", Decimal("12.5"))], evs

@check("pull_events clears the list")
def _():
    o = Order("o-1", "c-9"); o.add_item("1"); o.place(); o.pull_events()
    assert o.pull_events() == []

@check("failed place records nothing")
def _():
    o = Order("o-1", "c-9")
    raises(DomainError, o.place)
    assert o.pull_events() == []

@check("bus calls all handlers for that type, not others")
def _():
    bus, seen = EventBus(), []
    bus.subscribe(OrderPlaced, lambda e: seen.append(("email", e.order_id)))
    bus.subscribe(OrderPlaced, lambda e: seen.append(("loyalty", e.customer_id)))
    bus.subscribe(str, lambda e: seen.append("wrong"))
    bus.publish(OrderPlaced("o-1", "c-1", Decimal("1")))
    assert seen == [("email", "o-1"), ("loyalty", "c-1")], seen


report("LAB 05 - Domain Events")

# THINK:
# 1. Why should Order NOT call EmailService directly inside place()?
# 2. We save the order to the DB, then publish the event, then the process crashes
#    between the two. What is lost? Read concepts/domain-events.md
#    "7. The Transactional Outbox Pattern" and explain the fix in your own words.
# 3. Name 3 events in YOUR work domain. Are they facts the business cares about, or
#    technical noise like "RowUpdated"?
