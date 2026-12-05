"""
LAB 10 - Aggregate Design Canvas -> code: invariant OR corrective policy?
=========================================================================
READ FIRST (in the reader, section "DDD Crew"):
            ddd-crew/aggregate-design-canvas -> "3. State Transitions",
            "4. Enforced Invariants & 5. Corrective Policies", "6. Handled Commands & 7. Created Events",
            "8. Throughput"

THE CANVAS (filled in for you - your job is to turn it into code)
------------------------------------------------------------------
 1 Name          Conference  (one instance = one conference's ticket sales)
 2 Description   Sells a fixed number of seats. Must never sell more seats than exist.
 3 States        OPEN <-> SOLD_OUT  (automatic, when the last seat goes / a seat comes back)
                 OPEN or SOLD_OUT -> CLOSED (by CloseSales). CLOSED is final.
 4 Invariants    I1  booked seats <= capacity
                 I2  one seat per attendee
                 I3  nothing can be booked or cancelled when CLOSED
                 I4  you can only cancel a booking that exists
 6 Commands  ->  7 Events
     BookSeat(attendee)       -> SeatBooked                       (+ ConferenceSoldOut if it was the last seat)
     CancelBooking(attendee)  -> BookingCancelled(reason="by attendee")
     CloseSales()             -> SalesClosed
 A command that breaks a rule raises DomainError and produces NO events and NO state change.

PART A - write the Conference aggregate
  Conference(conference_id, capacity)      capacity >= 1, else DomainError. status "OPEN"
  handle(command) -> list of new events     (and the state is changed by those events)
  status, seats_left, attendees (a frozenset)

PART B - the other design: a corrective policy
  The canvas "Throughput" section says: a big conference has hundreds of clients booking at the
  same time -> one Conference aggregate = many concurrency conflicts.
  So the team made each Booking its own small aggregate. I1 is NOT enforced any more.
  Instead, a CORRECTIVE POLICY runs after the fact:

  overbooking_policy(conference_id, capacity, events) -> list of BookingCancelled
     - `events` is the full stream in time order (SeatBooked / BookingCancelled for that conference)
     - walk through it; every SeatBooked that arrives when all seats are taken is over capacity
     - return one BookingCancelled(conference_id, attendee, reason="overbooked") for each of them,
       in stream order (the LAST ones to book lose their seat)
     - a cancellation earlier in the stream frees a seat for later bookings

RUN:   python3 lab10_aggregate_canvas.py
"""
from dataclasses import dataclass
from checker import check, raises, report


class DomainError(Exception):
    pass

# --- commands (given) ---
@dataclass(frozen=True)
class BookSeat:
    attendee: str

@dataclass(frozen=True)
class CancelBooking:
    attendee: str

@dataclass(frozen=True)
class CloseSales:
    pass

# --- events (given) ---
@dataclass(frozen=True)
class SeatBooked:
    conference_id: str
    attendee: str

@dataclass(frozen=True)
class BookingCancelled:
    conference_id: str
    attendee: str
    reason: str

@dataclass(frozen=True)
class ConferenceSoldOut:
    conference_id: str

@dataclass(frozen=True)
class SalesClosed:
    conference_id: str


# === YOUR CODE START ===
class Conference:
    def __init__(self, conference_id, capacity):
        raise NotImplementedError

    def handle(self, command):
        raise NotImplementedError


def overbooking_policy(conference_id, capacity, events):
    raise NotImplementedError
# === YOUR CODE END ===


def snapshot(c):
    return (c.status, c.seats_left, c.attendees)


@check("A: a new conference is OPEN; capacity must be >= 1")
def _():
    c = Conference("C1", 2)
    assert snapshot(c) == ("OPEN", 2, frozenset()), snapshot(c)
    raises(DomainError, Conference, "C2", 0)

@check("A: BookSeat -> SeatBooked; last seat -> SeatBooked + ConferenceSoldOut")
def _():
    c = Conference("C1", 2)
    assert c.handle(BookSeat("ana")) == [SeatBooked("C1", "ana")]
    assert c.handle(BookSeat("bo")) == [SeatBooked("C1", "bo"), ConferenceSoldOut("C1")]
    assert snapshot(c) == ("SOLD_OUT", 0, frozenset({"ana", "bo"})), snapshot(c)

@check("A: I1 + I2 - no overselling, no double seat, and nothing changes")
def _():
    c = Conference("C1", 1)
    c.handle(BookSeat("ana"))
    before = snapshot(c)
    raises(DomainError, c.handle, BookSeat("bo"))
    raises(DomainError, c.handle, BookSeat("ana"))
    assert snapshot(c) == before
    c2 = Conference("C2", 5); c2.handle(BookSeat("ana"))
    raises(DomainError, c2.handle, BookSeat("ana"))

@check("A: cancel frees a seat; SOLD_OUT goes back to OPEN; I4 unknown attendee")
def _():
    c = Conference("C1", 1)
    c.handle(BookSeat("ana"))
    assert c.handle(CancelBooking("ana")) == [BookingCancelled("C1", "ana", "by attendee")]
    assert snapshot(c) == ("OPEN", 1, frozenset()), snapshot(c)
    raises(DomainError, c.handle, CancelBooking("ana"))

@check("A: I3 - CLOSED is final (from OPEN or SOLD_OUT)")
def _():
    c = Conference("C1", 1)
    c.handle(BookSeat("ana"))
    assert c.handle(CloseSales()) == [SalesClosed("C1")]
    before = snapshot(c)
    assert before[0] == "CLOSED"
    raises(DomainError, c.handle, BookSeat("bo"))
    raises(DomainError, c.handle, CancelBooking("ana"))
    raises(DomainError, c.handle, CloseSales())
    assert snapshot(c) == before

@check("A: an unknown command is rejected")
def _():
    raises(DomainError, Conference("C1", 1).handle, "please book me")

@check("B: no overbooking -> no corrective events")
def _():
    ev = [SeatBooked("C1", "a"), SeatBooked("C1", "b")]
    assert overbooking_policy("C1", 2, ev) == []

@check("B: the last bookers over capacity get cancelled, in stream order")
def _():
    ev = [SeatBooked("C1", x) for x in "abcde"]
    assert overbooking_policy("C1", 3, ev) == [
        BookingCancelled("C1", "d", "overbooked"), BookingCancelled("C1", "e", "overbooked")]

@check("B: an earlier cancellation frees a seat for a later booking")
def _():
    ev = [SeatBooked("C1", "a"), SeatBooked("C1", "b"),
          BookingCancelled("C1", "a", "by attendee"),
          SeatBooked("C1", "c"), SeatBooked("C1", "d")]
    assert overbooking_policy("C1", 2, ev) == [BookingCancelled("C1", "d", "overbooked")]


report("LAB 10 - Aggregate Design Canvas")

# THINK:
# 1. Part A enforces I1 as an INVARIANT. Part B turns it into a CORRECTIVE POLICY.
#    Who pays the price in each design? (the customer? the developer? the server?)
#    (aggregate-design-canvas -> "4. Enforced Invariants & 5. Corrective Policies")
# 2. Throughput: a team-lunch booking with 8 seats vs a festival with 50 000 seats.
#    Which design would you choose for each, and why? (-> "8. Throughput")
# 3. Size: a conference lives 3 months. A "Customer" aggregate lives 20 years.
#    What happens to the number of events? What does the canvas suggest? (-> "9. Size")
# 4. Draw the full canvas (all 9 sections) for the bank account of Lab 08.
#    Then compare with the "Naive bank account" example image in the repo.
