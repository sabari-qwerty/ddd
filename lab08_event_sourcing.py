"""
LAB 08 - Event Sourcing (advanced): state = replay of facts
===========================================================
READ FIRST: cheatsheet/events-cqrs-event-sourcing.md
            roadmap/08-advanced-topics.md -> "1. Advanced Event Sourcing and CQRS"

Instead of storing "balance = 70", we store what HAPPENED:
    AccountOpened, MoneyDeposited(100), MoneyWithdrawn(30)
and rebuild the state by replaying the events.

YOUR TASK - BankAccount
  - BankAccount.open(account_id)  -> new account with one AccountOpened event
  - deposit(amount) / withdraw(amount): amount > 0, withdraw cannot go below 0
      * commands CHECK rules and RECORD an event
      * _apply(event) is the ONLY place that changes state (balance, version)
  - uncommitted_events -> list of new events not yet saved
  - BankAccount.from_history(events) -> rebuilt account, no uncommitted events
  - version = number of events applied

  Projection (CQRS read side): build_balance_report(all_events) ->
      {account_id: balance} computed only from events.

RUN:   python3 lab08_event_sourcing.py
"""
from dataclasses import dataclass
from decimal import Decimal
from checker import check, raises, report


class DomainError(Exception):
    pass


@dataclass(frozen=True)
class AccountOpened:
    account_id: str

@dataclass(frozen=True)
class MoneyDeposited:
    account_id: str
    amount: Decimal

@dataclass(frozen=True)
class MoneyWithdrawn:
    account_id: str
    amount: Decimal


# === YOUR CODE START ===
class BankAccount:
    @classmethod
    def open(cls, account_id):
        raise NotImplementedError

    @classmethod
    def from_history(cls, events):
        raise NotImplementedError


def build_balance_report(all_events):
    raise NotImplementedError
# === YOUR CODE END ===


D = Decimal

@check("open records AccountOpened, version 1")
def _():
    a = BankAccount.open("A")
    assert a.uncommitted_events == [AccountOpened("A")] and a.version == 1 and a.balance == 0

@check("deposit / withdraw change balance through events")
def _():
    a = BankAccount.open("A"); a.deposit(D("100")); a.withdraw(D("30"))
    assert a.balance == D("70") and a.version == 3
    assert a.uncommitted_events[1:] == [MoneyDeposited("A", D("100")), MoneyWithdrawn("A", D("30"))]

@check("rules: positive amounts, no overdraft, no event on failure")
def _():
    a = BankAccount.open("A"); a.deposit(D("10"))
    raises(DomainError, a.deposit, D("0"))
    raises(DomainError, a.withdraw, D("11"))
    assert len(a.uncommitted_events) == 2

@check("rebuild from history gives the same state")
def _():
    h = [AccountOpened("A"), MoneyDeposited("A", D("50")), MoneyWithdrawn("A", D("20"))]
    a = BankAccount.from_history(h)
    assert a.balance == D("30") and a.version == 3 and a.uncommitted_events == []

@check("projection builds a read model from all events")
def _():
    ev = [AccountOpened("A"), AccountOpened("B"), MoneyDeposited("A", D("5")),
          MoneyDeposited("B", D("9")), MoneyWithdrawn("A", D("2"))]
    assert build_balance_report(ev) == {"A": D("3"), "B": D("9")}


report("LAB 08 - Event Sourcing + Projection")

# THINK:
# 1. A bug in withdraw() let some accounts go negative last month. With event sourcing,
#    what can you find out that a normal "balance" column could never tell you?
# 2. You rename MoneyWithdrawn -> CashWithdrawn. Old events are already stored.
#    What do you do? (08-advanced-topics.md -> "1.4 Event Versioning")
# 3. Would you use event sourcing for a blog's "comments" table? Why not?
#    (concepts/anti-patterns.md -> "14. Treating CQRS and Event Sourcing as Mandatory")
