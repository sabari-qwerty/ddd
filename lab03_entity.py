"""
LAB 03 - Entity: identity matters more than attributes
======================================================
READ FIRST: roadmap/01-foundations.md -> "7. Entities"
            concepts/anti-patterns.md -> "7. Confusing Entities and Value Objects"

Two customers both named "Sara Ahmadi" are different people.
The same customer who changes her email is still the same customer.

YOUR TASK
  1. CustomerId(value)  - Value Object, value must be a non-empty string -> else DomainError
  2. EmailAddress(value) - Value Object, must contain exactly one "@" with text on both sides,
                           stored lower-case ("Sara@X.com" -> "sara@x.com")
  3. Customer(customer_id, name, email)  - Entity
       - equal ONLY when ids are equal (name/email do not matter)
       - hashable by id
       - change_email(new_email: EmailAddress) - behavior, not a public setter
       - name must not be empty -> DomainError

RUN:   python3 lab03_entity.py
"""
from checker import check, raises, report


class DomainError(Exception):
    pass


# === YOUR CODE START ===
class CustomerId:
    def __init__(self, value):
        raise NotImplementedError


class EmailAddress:
    def __init__(self, value):
        raise NotImplementedError


class Customer:
    def __init__(self, customer_id, name, email):
        raise NotImplementedError
# === YOUR CODE END ===


@check("CustomerId must not be empty")
def _():
    raises(DomainError, CustomerId, "")
    assert CustomerId("c-1") == CustomerId("c-1")

@check("EmailAddress validates and lower-cases")
def _():
    assert EmailAddress("Sara@Shop.COM").value == "sara@shop.com"
    for bad in ["sara", "@x.com", "sara@", "a@b@c"]:
        raises(DomainError, EmailAddress, bad)

@check("same id, different data -> SAME customer")
def _():
    a = Customer(CustomerId("c-1"), "Sara", EmailAddress("s@x.com"))
    b = Customer(CustomerId("c-1"), "Sara A.", EmailAddress("other@x.com"))
    assert a == b and hash(a) == hash(b)

@check("same data, different id -> DIFFERENT customers")
def _():
    a = Customer(CustomerId("c-1"), "Sara", EmailAddress("s@x.com"))
    b = Customer(CustomerId("c-2"), "Sara", EmailAddress("s@x.com"))
    assert a != b

@check("change_email keeps identity")
def _():
    a = Customer(CustomerId("c-1"), "Sara", EmailAddress("s@x.com"))
    a.change_email(EmailAddress("new@x.com"))
    assert a.email == EmailAddress("new@x.com")
    assert a == Customer(CustomerId("c-1"), "Sara", EmailAddress("s@x.com"))

@check("name is required")
def _():
    raises(DomainError, Customer, CustomerId("c-1"), " ", EmailAddress("s@x.com"))


report("LAB 03 - Entity")

# THINK:
# 1. In the Shipping context, is the customer's Address an Entity or a Value Object?
#    What about in a "Address Book" app where users edit saved addresses?
# 2. Why did we write change_email() instead of `customer.email = ...`?
#    What could change_email() do later that a setter can't?
