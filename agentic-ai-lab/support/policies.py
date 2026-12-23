"""Store rules from Section 8.2 of the lab. The knowledge and order agents only see these."""

POLICIES = {
    "shipping": "Standard shipping takes three to five business days.",
    "returns": (
        "Unopened items may be returned within 30 days of delivery. "
        "Staff review all refunds."
    ),
    "damage": (
        "For damaged goods, keep the packaging and request a staff inspection. "
        "Staff review all refunds."
    ),
}

ALIASES = {
    "shipping": "shipping", "delivery": "shipping", "ship": "shipping",
    "returns": "returns", "return": "returns", "refund": "returns", "refunds": "returns",
    "damage": "damage", "damaged": "damage", "broken": "damage",
}


def lookup(topic: str) -> str:
    key = ALIASES.get((topic or "").strip().lower())
    if key is None:
        return f"Unknown topic '{topic}'. Known topics: shipping, returns, damage."
    return POLICIES[key]
