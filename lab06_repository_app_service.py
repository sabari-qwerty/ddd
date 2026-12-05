"""
LAB 06 - Repository + Application Service (use case)
====================================================
READ FIRST: roadmap/01-foundations.md -> "11. Repositories" and "12. Services"
            architecture/hexagonal-architecture.md -> "Ports" / "Adapters"

Application Service = the use case "conductor": load -> call domain -> save -> publish.
It contains NO business rules. The rules stay in the aggregate.
Repository = "a collection of aggregates" - the domain does not know about SQL.

YOUR TASK
  1. InMemoryOrderRepository with: next_id() -> "order-1", "order-2"...,
     add(order), get(order_id) (unknown id -> OrderNotFound), save(order)
     Tip: store a COPY (copy.deepcopy) so unsaved changes are not visible - like a real DB.
  2. PlaceOrderService(repo, bus).execute(order_id):
       load order, call order.place(), repo.save(order), publish pulled events.
  3. If place() fails, nothing is saved and nothing is published.

RUN:   python3 lab06_repository_app_service.py
"""
import copy
from checker import check, raises, report


class DomainError(Exception):
    pass


class OrderNotFound(Exception):
    pass


class Order:  # given - a tiny aggregate
    def __init__(self, order_id, items=0):
        self.order_id, self.items, self.status, self._events = order_id, items, "DRAFT", []

    def place(self):
        if self.status != "DRAFT" or self.items == 0:
            raise DomainError("cannot place")
        self.status = "PLACED"
        self._events.append(("OrderPlaced", self.order_id))

    def pull_events(self):
        evs, self._events = self._events, []
        return evs


class RecordingBus:  # given - a fake bus for tests
    def __init__(self):
        self.published = []

    def publish(self, e):
        self.published.append(e)


# === YOUR CODE START ===
class InMemoryOrderRepository:
    def next_id(self):
        raise NotImplementedError


class PlaceOrderService:
    def __init__(self, repo, bus):
        raise NotImplementedError

    def execute(self, order_id):
        raise NotImplementedError
# === YOUR CODE END ===


@check("next_id gives order-1, order-2")
def _():
    r = InMemoryOrderRepository()
    assert [r.next_id(), r.next_id()] == ["order-1", "order-2"]

@check("get unknown -> OrderNotFound")
def _():
    raises(OrderNotFound, InMemoryOrderRepository().get, "x")

@check("unsaved changes are not visible (repo stores a copy)")
def _():
    r = InMemoryOrderRepository(); o = Order("o-1", 1); r.add(o)
    o.status = "HACKED"
    assert r.get("o-1").status == "DRAFT"

@check("use case: places, saves, publishes")
def _():
    r, bus = InMemoryOrderRepository(), RecordingBus(); r.add(Order("o-1", 2))
    PlaceOrderService(r, bus).execute("o-1")
    assert r.get("o-1").status == "PLACED"
    assert bus.published == [("OrderPlaced", "o-1")]

@check("use case failure: nothing saved, nothing published")
def _():
    r, bus = InMemoryOrderRepository(), RecordingBus(); r.add(Order("o-1", 0))
    raises(DomainError, PlaceOrderService(r, bus).execute, "o-1")
    assert r.get("o-1").status == "DRAFT" and bus.published == []


report("LAB 06 - Repository + Application Service")

# THINK:
# 1. Your teammate puts `if order.items > 50: raise ...` inside PlaceOrderService.
#    Why is that a smell? (concepts/anti-patterns.md -> "2. Anemic Domain Model",
#    "9. The Service Layer as a Second Domain Model")
# 2. You tested the whole use case with NO database. Which architecture idea made
#    that possible? Draw the port and the adapter.
# 3. Why does the repository have get/save for ORDERS, but no repository for OrderLine?
