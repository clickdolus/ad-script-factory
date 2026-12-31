"""Compliance checking for ad scripts — banned phrases per product line."""

from typing import NamedTuple

BANNED: dict[str, list[str]] = {
    "aca": [
        "guaranteed $0 premium",
        "guaranteed zero dollar premium",
        "free plan",
        "free health insurance",
        "lowest price guaranteed",
        "cheapest plan",
        "no cost plan",
        "everyone qualifies",
        "qualify no matter what",
        "guaranteed coverage",
        "pre-existing conditions don't matter",
        "unlimited benefits",
    ],
    "medicare": [
        "DM me",
        "dm me",
        "slide into my dms",
        "message me",
        "text me",
        "guaranteed coverage",
        "best medicare plan",
        "government is giving away",
        "free money",
        "everyone gets",
        "no cost to you ever",
        "switch anytime",
    ],
    "final_expense": [
        "no questions asked",
        "guaranteed approval",
        "anyone can get approved",
        "no medical exam ever",
        "pre-existing conditions accepted always",
        "pay out immediately",
        "instant payout",
        "tax-free guaranteed",
    ],
    "auto": [
        "lowest rates guaranteed",
        "cheapest car insurance",
        "guaranteed savings",
        "everyone pays less",
        "we beat any price",
        "price match guarantee",
        "zero down guaranteed",
    ],
}

# Banned CTA phrases (apply to all products)
BANNED_CTA_GLOBAL: list[str] = [
    "act now or lose coverage",
    "limited time — you must call",
    "call before midnight",
    "operators standing by 24/7",
]


class ComplianceViolation(NamedTuple):
    field: str
    phrase: str
    reason: str


def check_script(product: str, hook: str, body: str, cta: str, visual_notes: str = "") -> list[ComplianceViolation]:
    """Return a list of compliance violations found in the script fields."""
    violations: list[ComplianceViolation] = []
    product_banned = BANNED.get(product, [])

    fields = {
        "hook": hook,
        "body": body,
        "cta": cta,
        "visual_notes": visual_notes,
    }

    for field_name, text in fields.items():
        lower = text.lower()

        for phrase in product_banned:
            if phrase.lower() in lower:
                violations.append(
                    ComplianceViolation(
                        field=field_name,
                        phrase=phrase,
                        reason=f"Banned for {product.upper()} ads",
                    )
                )

        for phrase in BANNED_CTA_GLOBAL:
            if phrase.lower() in lower:
                violations.append(
                    ComplianceViolation(
                        field=field_name,
                        phrase=phrase,
                        reason="Globally banned high-pressure CTA phrase",
                    )
                )

    return violations


def is_compliant(product: str, hook: str, body: str, cta: str, visual_notes: str = "") -> bool:
    return len(check_script(product, hook, body, cta, visual_notes)) == 0
