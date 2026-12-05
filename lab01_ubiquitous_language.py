"""
LAB 01 - Ubiquitous Language: make the code speak the business
================================================================
READ FIRST (in the reader): roadmap/01-foundations.md -> "6. Ubiquitous Language"
                            concepts/ubiquitous-language.md

THE STORY
---------
A domain expert at a streaming company tells you:

  "A new subscription starts as a TRIAL. When the customer pays, we ACTIVATE it.
   An active subscription can be PAUSED, and a paused one can be RESUMED.
   A customer can CANCEL at any time, but they must tell us why.
   A cancelled subscription is finished - nothing can happen to it any more."

Today the code looks like this (real legacy code, nobody understands it):

    def upd(s, c, r=None):
        if c == 1 and s["st"] == 0: s["st"] = 1
        elif c == 2 and s["st"] == 1: s["st"] = 2
        elif c == 3 and s["st"] == 2: s["st"] = 1
        elif c == 4 and s["st"] != 9: s["st"] = 9; s["r"] = r

YOUR TASK
---------
Rewrite it as a class `Subscription` that uses the EXPERT'S words:
  - attribute  `status`  -> one of "TRIAL", "ACTIVE", "PAUSED", "CANCELLED"
  - methods    activate(), pause(), resume(), cancel(reason)
  - attribute  `cancellation_reason` (None until cancelled)
  - a forbidden move raises DomainError (e.g. pause() a TRIAL)
  - cancel("") or cancel("   ") raises DomainError (the reason is required)

RUN:   python3 lab01_ubiquitous_language.py
"""
from checker import check, raises, report


class DomainError(Exception):
    pass


# === YOUR CODE START ===
class Subscription:
    def __init__(self):
        self.status = "TRIAL"
        self.cancellation_reason = ""

    def activate(self): 

        if self.status == "TRIAL": 
            self.status = "ACTIVE"
            return 

        if self.status == "CANCELLED": 
            raise DomainError("Subscripiton Will  Cancel")
        

    def pause(self): 
        if self.status != "ACTIVE":
            raise DomainError(f"cannot pause a ${self.status} subascripiton")

        if self.status == "TRIAL": 
            raise  DomainError("cannot pause a TRIAL (DomainError)") 
        if self.status == "CANCELLED": 
                raise DomainError("Subscripiton Will  Cancel")
            
        self.status = "PAUSED"
            
            

    def resume(self):

        if self.status == "PAUSED": 
            self.status = "ACTIVE"
            return

        if self.status == "ACTIVE": 

            raise DomainError("cannot resume active subacription")

        if self.status == "CANCELLED": 
                raise DomainError("Subscripiton Will  Cancel")
            
           
        

    def cancel(self, reason: str): 
      

        if not len(reason.strip()):

            raise DomainError("cancel needs a real reason")


        if self.status == "CANCELLED": 
                raise DomainError("Subscripiton Will  Cancel")


        self.status = "CANCELLED"
        self.cancellation_reason = reason
            
        

    # TODO: activate(), pause(), resume(), cancel(reason)
# === YOUR CODE END ===


@check("a new subscription starts as TRIAL")
def _():
    assert Subscription().status == "TRIAL"

@check("activate: TRIAL -> ACTIVE")
def _():
    s = Subscription(); s.activate()
    assert s.status == "ACTIVE"

@check("pause and resume: ACTIVE -> PAUSED -> ACTIVE")
def _():
    s = Subscription(); s.activate(); s.pause()
    assert s.status == "PAUSED"
    s.resume()
    assert s.status == "ACTIVE"

@check("cannot pause a TRIAL (DomainError)")
def _():
    raises(DomainError, Subscription().pause)

@check("cannot resume an ACTIVE subscription")
def _():
    s = Subscription(); s.activate()
    raises(DomainError, s.resume)

@check("cancel needs a real reason")
def _():
    s = Subscription()
    raises(DomainError, s.cancel, "")
    raises(DomainError, s.cancel, "   ")

@check("cancel stores the reason; a cancelled subscription is finished")
def _():
    s = Subscription(); s.activate(); s.cancel("too expensive")
    assert s.status == "CANCELLED" and s.cancellation_reason == "too expensive"
    raises(DomainError, s.activate)
    raises(DomainError, s.resume)
    raises(DomainError, s.cancel, "again")

report("LAB 01 - Ubiquitous Language")

# THINK (answer out loud, or tell Claude):
# 1. The legacy code used 0,1,2,9. What did a new developer have to know to read it?
#    Where did that knowledge live?
# 2. The expert said "cancel". Your teammate wants to call it `deactivate()` because
#    "it's more generic". What do you answer?
# 3. Is "PAUSED" the same thing in the Billing team's world? (hint: bounded contexts)
