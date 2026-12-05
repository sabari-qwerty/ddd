"""
LAB 04 - Aggregate: Order protects its own rules
================================================
READ FIRST: roadmap/01-foundations.md -> "9. Aggregates and Aggregate Roots"
            concepts/aggregates.md   (sections 1-5)
            checklists/aggregate-design.md

THE RULES (invariants) the business gave you:
  R1  An order is DRAFT until it is placed. Only a DRAFT order can be changed.
  R2  Adding the same product again increases its quantity (no duplicate lines).
  R3  Quantity per line: 1..10.
  R4  An order cannot be placed if it is empty.
  R5  Order total may not exceed 1000 EUR (the order is rejected, not cut).
  R6  Order lines are INSIDE the aggregate: outside code reads them but cannot change them.

YOUR TASK - write the Order aggregate root:
  Order(order_id: str, customer_id: str)       -> status "DRAFT"
  add_item(product_id: str, unit_price: Money, quantity: int)
  remove_item(product_id)
  place()                                       -> status "PLACED"
  total() -> Money (Money("0","EUR") when empty)
  lines   -> a read-only view: tuple of OrderLine (product_id, unit_price, quantity)

Money from Lab 02 is GIVEN below so you can focus on the aggregate.
RUN:   python3 lab04_aggregate.py
"""
from dataclasses import dataclass
from decimal import Decimal
from checker import check, raises, report


class DomainError(Exception):
    pass


@dataclass(frozen=True)
class Money:  # given (the solution to lab 02, simplified)
    amount: Decimal
    currency: str = "EUR"

    def __post_init__(self):
        object.__setattr__(self, "amount", Decimal(str(self.amount)))
        if self.amount < 0:
            raise DomainError("negative money")

    def add(self, o):
        if o.currency != self.currency:
            raise DomainError("currency mismatch")
        return Money(self.amount + o.amount, self.currency)

    def times(self, n):
        return Money(self.amount * n, self.currency)


# === YOUR CODE START ===
@dataclass(frozen=True)
class OrderLine:
    product_id: str
    unit_price: Money
    quantity: int


class Order:
    MAX_TOTAL = Money("1000")

    def __init__(self, order_id, customer_id):
        raise NotImplementedError
# === YOUR CODE END ===


def new():
    return Order("o-1", "c-1")

@check("new order is DRAFT, empty, total 0")
def _():
    o = new()
    assert o.status == "DRAFT" and o.lines == () and o.total() == Money("0")

@check("add_item and total")
def _():
    o = new(); o.add_item("p-1", Money("10"), 2); o.add_item("p-2", Money("5"), 1)
    assert o.total() == Money("25")

@check("R2 same product merges quantity")
def _():
    o = new(); o.add_item("p-1", Money("10"), 2); o.add_item("p-1", Money("10"), 3)
    assert len(o.lines) == 1 and o.lines[0].quantity == 5

@check("R3 quantity 1..10 (also after merging)")
def _():
    o = new()
    raises(DomainError, o.add_item, "p-1", Money("1"), 0)
    raises(DomainError, o.add_item, "p-1", Money("1"), 11)
    o.add_item("p-1", Money("1"), 8)
    raises(DomainError, o.add_item, "p-1", Money("1"), 3)
    assert o.lines[0].quantity == 8, "a rejected change must leave the order unchanged"

@check("R4 cannot place an empty order")
def _():
    raises(DomainError, new().place)

@check("R5 total over 1000 EUR is rejected and nothing changes")
def _():
    o = new(); o.add_item("p-1", Money("600"), 1)
    raises(DomainError, o.add_item, "p-2", Money("500"), 1)
    assert o.total() == Money("600")

@check("R1 placed order cannot change")
def _():
    o = new(); o.add_item("p-1", Money("10"), 1); o.place()
    assert o.status == "PLACED"
    raises(DomainError, o.add_item, "p-2", Money("1"), 1)
    raises(DomainError, o.remove_item, "p-1")
    raises(DomainError, o.place)

@check("R6 lines cannot be changed from outside")
def _():
    o = new(); o.add_item("p-1", Money("10"), 1)
    assert isinstance(o.lines, tuple), "expose lines as a tuple (a copy), not your internal list"
    raises(Exception, setattr, o.lines[0], "quantity", 99)

@check("remove_item of unknown product -> DomainError")
def _():
    raises(DomainError, new().remove_item, "nope")


report("LAB 04 - Order Aggregate")

# THINK:
# 1. Should Customer be INSIDE the Order aggregate? Why do we keep only customer_id?
#    (concepts/aggregates.md -> "5. Reference Other Aggregates by Identity")
# 2. New rule: "a customer may have at most 3 unpaid orders". Can the Order aggregate
#    protect this alone? If not, who does? (aggregates.md -> "6. Cross-Aggregate Consistency")
# 3. Two cashiers edit the same order at the same time. What breaks R5? How would a
#    version number help?
