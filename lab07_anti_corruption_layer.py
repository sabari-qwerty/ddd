"""
LAB 07 - Anti-Corruption Layer: don't let legacy words leak in
==============================================================
READ FIRST: concepts/anti-corruption-layer.md (sections 1-3)  <- the C# example there
            is exactly this lab, in Python.
            practices/context-mapping.md

The old transport system sends you this dict:
    {"WaybillNo": "WB-77", "StatusCode": 2, "CargoWeight": "1250.5",
     "RegistrationDate": "2026-11-02T08:30:00+00:00"}

Your clean model speaks the language of YOUR context:
    Shipment(shipment_id, status: ShipmentStatus, cargo_weight_kg: Decimal, registered_at: datetime)

YOUR TASK - write LegacyShipmentTranslator.translate(raw: dict) -> Shipment
  - StatusCode 1,2,3,4 -> REGISTERED, IN_TRANSIT, DELIVERED, CANCELLED
  - unknown code             -> LegacyIntegrationError (never guess!)
  - bad / missing date       -> LegacyIntegrationError mentioning the waybill number
  - weight string -> Decimal; negative weight -> LegacyIntegrationError
  - The Shipment object must NOT have legacy field names (no "WaybillNo", "StatusCode")

RUN:   python3 lab07_anti_corruption_layer.py
"""
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum
from checker import check, raises, report


class LegacyIntegrationError(Exception):
    pass


class ShipmentStatus(Enum):
    REGISTERED = "REGISTERED"
    IN_TRANSIT = "IN_TRANSIT"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"


@dataclass(frozen=True)
class Shipment:
    shipment_id: str
    status: ShipmentStatus
    cargo_weight_kg: Decimal
    registered_at: datetime


# === YOUR CODE START ===
class LegacyShipmentTranslator:
    def translate(self, raw: dict) -> Shipment:
        raise NotImplementedError
# === YOUR CODE END ===


GOOD = {"WaybillNo": "WB-77", "StatusCode": 2, "CargoWeight": "1250.5",
        "RegistrationDate": "2026-11-02T08:30:00+00:00"}

@check("translates a good record")
def _():
    s = LegacyShipmentTranslator().translate(GOOD)
    assert s == Shipment("WB-77", ShipmentStatus.IN_TRANSIT, Decimal("1250.5"),
                         datetime(2026, 11, 2, 8, 30, tzinfo=timezone.utc)), s

@check("all 4 status codes map")
def _():
    t = LegacyShipmentTranslator()
    got = [t.translate({**GOOD, "StatusCode": c}).status for c in (1, 2, 3, 4)]
    assert got == list(ShipmentStatus)

@check("unknown status code is rejected, not guessed")
def _():
    raises(LegacyIntegrationError, LegacyShipmentTranslator().translate, {**GOOD, "StatusCode": 7})

@check("bad date -> error that names the waybill")
def _():
    try:
        LegacyShipmentTranslator().translate({**GOOD, "RegistrationDate": "31/31/99"})
    except LegacyIntegrationError as e:
        assert "WB-77" in str(e), "put the waybill number in the message"
        return
    raise AssertionError("expected LegacyIntegrationError")

@check("missing field -> LegacyIntegrationError (not KeyError)")
def _():
    raw = dict(GOOD); del raw["RegistrationDate"]
    raises(LegacyIntegrationError, LegacyShipmentTranslator().translate, raw)

@check("negative weight rejected")
def _():
    raises(LegacyIntegrationError, LegacyShipmentTranslator().translate, {**GOOD, "CargoWeight": "-3"})


report("LAB 07 - Anti-Corruption Layer")

# THINK:
# 1. Without the translator, where would `if status_code == 2` end up in your code
#    after one year? Why is that "corruption"?
# 2. The legacy team adds status code 5 tomorrow. Where do you change code? How many places?
# 3. ACL vs Conformist vs Shared Kernel - when would you NOT build an ACL?
#    (practices/context-mapping.md)
