"""
LAB 02 - Value Object: Money
============================
READ FIRST: roadmap/01-foundations.md -> "8. Value Objects"
            cheatsheet/tactical-design.md

A Value Object has NO identity. Two 10 EUR notes are interchangeable.
It is IMMUTABLE and it VALIDATES itself, so an invalid Money can never exist.

YOUR TASK - write class Money(amount, currency):
  - amount is a Decimal (accept "12.50" strings or Decimals), currency like "EUR"
  - negative amount           -> DomainError
  - currency not 3 UPPERCASE letters -> DomainError
  - Money("10","EUR") == Money("10.00","EUR")   (equal by VALUE)
  - usable as dict key / in a set (hashable)
  - m.amount = 5  -> must fail (immutable). Tip: @dataclass(frozen=True) or __setattr__
  - add(other)      -> NEW Money; different currencies -> DomainError
  - times(quantity) -> NEW Money (quantity is an int >= 0)

RUN:   python3 lab02_value_object.py
"""
from decimal import Decimal
from checker import check, raises, report


class DomainError(Exception):
    pass


# === YOUR CODE START ===
class Money:
    def __init__(self, amount, currency):
        raise NotImplementedError  # TODO
# === YOUR CODE END ===


@check("stores amount as Decimal and currency")
def _():
    m = Money("12.50", "EUR")
    assert m.amount == Decimal("12.50") and isinstance(m.amount, Decimal)
    assert m.currency == "EUR"

@check("negative amount is impossible")
def _():
    raises(DomainError, Money, "-1", "EUR")

@check("currency must be 3 uppercase letters")
def _():
    raises(DomainError, Money, "1", "eur")
    raises(DomainError, Money, "1", "EURO")

@check("equal by value, not by identity")
def _():
    assert Money("10", "EUR") == Money("10.00", "EUR")
    assert Money("10", "EUR") != Money("10", "USD")

@check("hashable: works in a set")
def _():
    assert len({Money("5", "EUR"), Money("5.0", "EUR")}) == 1

@check("immutable: cannot change amount")
def _():
    m = Money("1", "EUR")
    raises(Exception, setattr, m, "amount", Decimal("5"))
    assert m.amount == Decimal("1")

@check("add returns a NEW Money")
def _():
    a, b = Money("1.10", "EUR"), Money("2.20", "EUR")
    c = a.add(b)
    assert c == Money("3.30", "EUR") and a == Money("1.10", "EUR")

@check("cannot add EUR to USD")
def _():
    raises(DomainError, Money("1", "EUR").add, Money("1", "USD"))

@check("times(quantity)")
def _():
    assert Money("2.50", "EUR").times(3) == Money("7.50", "EUR")


report("LAB 02 - Money Value Object")

# THINK:
# 1. Why is `price: float` in an Order a bug waiting to happen? (try 0.1 + 0.2 in python)
# 2. A Customer has an address. When the customer moves, do you CHANGE the address
#    object or REPLACE it? Why does the answer make Address a Value Object?
# 3. Could "Money" be an Entity in some domain? (think: a central bank tracking banknotes)
