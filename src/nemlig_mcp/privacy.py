"""Strip personal data from API responses before they reach the model.

Basket and order-history responses embed the account holder's full name,
street address, phone number, email, door code and delivery instructions.
None of that is needed to reason about groceries, and everything an MCP tool
returns lands in the model's context and the conversation transcript. So it is
removed by default.

Keys are matched case-insensitively: the legacy webapi uses PascalCase and the
newer productbff API (order history) uses camelCase for the same fields.
"""

from __future__ import annotations

from typing import Any

# Whole sub-objects that are nothing but personal data.
PERSONAL_BLOCKS = frozenset({"invoiceaddress", "deliveryaddress"})

# Individual identifying fields that appear outside those blocks.
# Door codes and delivery notes give physical access to the home.
PERSONAL_FIELDS = frozenset({
    "customername", "customerid", "mobilenumber", "phonenumber", "contactperson",
    "email", "doorcode", "deliverydoorcode", "unattendednotes", "deliverymessage",
})

PERSONAL_KEYS = PERSONAL_BLOCKS | PERSONAL_FIELDS

REDACTED = "[redacted by nemlig-mcp]"


def scrub(value: Any) -> Any:
    """Recursively drop personal data from a decoded JSON structure.

    Address blocks are replaced with a marker rather than deleted, so a model
    can still tell that an order *had* a delivery address.
    """
    if isinstance(value, dict):
        return {
            key: REDACTED if key.lower() in PERSONAL_KEYS else scrub(item)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [scrub(item) for item in value]
    return value
