"""Compliance checking for ad scripts — banned phrases per product line."""

import re
from typing import NamedTuple

# Negation words that make an immediately following banned phrase compliant.
# e.g. "no agent calls" or "without sign up" should NOT be flagged.
_NEGATION_RE = re.compile(
    r'\b(no|without|zero|never|not)\s+$',
    re.IGNORECASE,
)

# --- Product-specific: auto is self-serve — agent language contradicts the model ---
AUTO_BANNED: list[str] = [
    "licensed agent",
    "get matched with an agent",
    "agent will call",
    "connected me with an agent",
    "agent calls back",
    "agent calls",
    "we'll walk you through",
    "agent who'll show you",
    # additional variants
    "matched with an agent",
    "connected to an agent",
    "get connected to an agent",
    "connected with a licensed",
    "speak with an agent",
    "talk to an agent",
    "agent will contact",
]

# --- Product-specific: medicare/aca/final_expense are lead-gen —
#     self-serve language contradicts the model ---
LEADGEN_BANNED: list[str] = [
    "no agent",
    "no calls",
    "no agent will contact you",
    "just compare yourself",
    "no one calls me back",
    "nobody calls me",
    "no agent blowing up my phone",
    # additional variants
    "no one calls",
    "nobody calls",
    "compare on your own",
    "no sign-up",
    "no signup",
]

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
        "reply to get quote",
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

# Banned for aca specifically (direct solicitation)
BANNED_ACA_EXTRA: list[str] = [
    "dm me",
    "text me",
    "reply to get quote",
]

# Phrases that imply we are an insurer, not a comparison tool — all products
BANNED_INSURER_IMPERSONATION: list[str] = [
    "claims approved",
    "submit a claim",
    "bundle auto and home",
    "sign up",
    "welcome.",
]

# Claims constraint — the tool shows price/coverage only, not claims data
BANNED_CLAIMS: list[str] = [
    "claim",
    "claims",
    "claim speed",
    "claims processing",
    "claims approved",
    "fast on claims",
    "drag their feet",
    "fast claims",
    "slow claim",
    "claim process",
    "claim approval",
    "claim denial",
    "claim service",
    "file a claim",
    "filing a claim",
    "claim adjuster",
    "claim took",
    "claim will take",
    "waiting on a claim",
    "claim dragging",
    "claim experience",
]

# Outcome-claim phrases — allowed only when the stem supplies the outcome figure.
OUTCOME_PHRASES: list[str] = [
    "and now i'm saving",
    "now i save",
    "ended up saving",
    "after i switched",
    "since i switched",
    "my new rate is",
]

# Banned CTA phrases (apply to all products)
BANNED_CTA_GLOBAL: list[str] = [
    "act now or lose coverage",
    "limited time — you must call",
    "call before midnight",
    "operators standing by 24/7",
]

# Cashvertising drift — hype / direct-mail tone patterns that contradict Stefan voice
CASHVERTISING_DRIFT_PHRASES: list[str] = [
    "attention:",
    "discover the secret",
    "finally!",
    "imagine waking up",
    "don't miss out",
    "act now",
    "limited time",
    "hurry!",
    "insurance companies don't want you to know",
    "once-in-a-lifetime",
    "save big today",
]


def check_cashvertising_drift(script: str) -> tuple[bool, str]:
    """Return (ok, reason). Flags hype/direct-mail tone patterns."""
    hits = [p for p in CASHVERTISING_DRIFT_PHRASES if p in script.lower()]
    if hits:
        return False, f"Cashvertising drift detected: {hits}"
    return True, "OK"


# ── Soft quality gate ─────────────────────────────────────────────────────────

# Full criterion list (seven checks). Automated: extreme_specificity,
# no_generic_claims, single_cta. The rest require human review.
KILLER_AD_CHECK: list[str] = [
    "biggest_benefit_in_hook",   # Is the hook's benefit clear in line 1?
    "extreme_specificity",       # At least one concrete number or detail?
    "means_end_bridge",          # Does the feature connect to an end value?
    "single_cta",                # Exactly one action, not two?
    "mental_movie",              # Can the viewer picture the scene?
    "inertia_named",             # Does it name why they haven't acted?
    "no_generic_claims",         # No "SO many drivers" / "tons of people"?
    "cashvertising_drift",       # No hype/direct-mail tone patterns?
]

# Criteria run automatically in run_quality_check()
KILLER_AD_AUTOMATED: frozenset[str] = frozenset({
    "extreme_specificity",
    "no_generic_claims",
    "single_cta",
    "cashvertising_drift",
})

# Phrases flagged by no_generic_claims
GENERIC_CLAIM_PHRASES: list[str] = [
    "so many drivers",
    "tons of people",
    "countless drivers",
    "so many people",
    "millions of people",
    "everyone is",
    "people everywhere",
    "drivers everywhere",
    "a lot of people",
    "many people",
    "most people",
    "most drivers",
]

# Action verbs used to detect multiple CTAs in a single CTA field
_CTA_ACTION_RE = re.compile(
    r'\b(tap|click|go|see|check|visit|call|get|compare|find|start|look)\b',
    re.IGNORECASE,
)

_LEADGEN_PRODUCTS = {"medicare", "aca", "final_expense"}

# Regex for dollar amounts and percentages
_DOLLAR_RE = re.compile(r'\$[\d,]+(?:\.\d+)?')
_PERCENT_RE = re.compile(r'\b\d+(?:\.\d+)?%')


def _is_negated(text_lower: str, phrase_lower: str) -> bool:
    """Return True if every occurrence of phrase in text is immediately preceded by a negation word."""
    matches = list(re.finditer(re.escape(phrase_lower), text_lower))
    if not matches:
        return False
    for m in matches:
        prefix = text_lower[:m.start()]
        if not _NEGATION_RE.search(prefix):
            return False
    return True


def extract_numbers(text: str) -> set[str]:
    """Extract dollar amounts and percentages from text, normalized (no commas)."""
    dollars = {m.group().replace(',', '') for m in _DOLLAR_RE.finditer(text)}
    percents = {m.group() for m in _PERCENT_RE.finditer(text)}
    return dollars | percents


class QualityFlag(NamedTuple):
    criterion: str
    note: str
    automated: bool = True


def run_quality_check(hook: str, body: str, cta: str) -> list[QualityFlag]:
    """Run the automatable subset of KILLER_AD_CHECK. Returns flags for failing criteria.

    Checks run: extreme_specificity, no_generic_claims, single_cta.
    Remaining criteria (biggest_benefit_in_hook, means_end_bridge,
    mental_movie, inertia_named) require human review.
    """
    flags: list[QualityFlag] = []
    combined = hook + " " + body

    # extreme_specificity — needs at least one dollar/percent figure or
    # a concrete specificity marker (page N, N minutes, N years, etc.)
    has_number = bool(extract_numbers(combined))
    has_concrete = bool(re.search(
        r'\b(page \w+|\d+ minutes?|\d+ hours?|\d+ years?|\d+ months?|\d+ days?)\b',
        combined, re.IGNORECASE,
    ))
    if not has_number and not has_concrete:
        flags.append(QualityFlag(
            criterion="extreme_specificity",
            note="No concrete number, dollar figure, or specific detail found in hook or body",
        ))

    # no_generic_claims — scan hook + body for vague social-proof phrases
    for phrase in GENERIC_CLAIM_PHRASES:
        if phrase.lower() in combined.lower():
            flags.append(QualityFlag(
                criterion="no_generic_claims",
                note=f"Generic claim phrase: {phrase!r}",
            ))
            break  # one flag per criterion

    # single_cta — flag if the CTA field contains more than two distinct action verbs,
    # excluding verbs inside negated phrases ("no agents call back" → "call" skipped)
    _NEGATED_VERB_RE = re.compile(
        r'\b(?:no|not|never|without|zero)\s+\S+\s+(\w+)', re.IGNORECASE
    )
    negated_verbs = {m.group(1).lower() for m in _NEGATED_VERB_RE.finditer(cta)}
    action_hits = _CTA_ACTION_RE.findall(cta)
    unique_actions = {a.lower() for a in action_hits} - negated_verbs
    if len(unique_actions) > 2:
        flags.append(QualityFlag(
            criterion="single_cta",
            note=f"CTA may contain multiple actions: {sorted(unique_actions)}",
        ))

    # cashvertising_drift — hype / direct-mail tone in any field
    for field_text in [hook, body, cta]:
        drift_ok, drift_reason = check_cashvertising_drift(field_text)
        if not drift_ok:
            flags.append(QualityFlag(
                criterion="cashvertising_drift",
                note=drift_reason,
            ))
            break  # one flag total — caller sees the reason

    return flags


def check_outcome(script: str, has_outcome_variable: bool) -> tuple[bool, str]:
    """Return (ok, reason). Flags outcome-claim phrases when no outcome variable was supplied."""
    if has_outcome_variable:
        return True, "OK — outcome variable supplied"
    for phrase in OUTCOME_PHRASES:
        if phrase.lower() in script.lower():
            return False, f"Outcome claim without supplied figure: {phrase}"
    return True, "OK"


class ComplianceViolation(NamedTuple):
    field: str
    phrase: str
    reason: str


def check_script(
    product: str,
    hook: str,
    body: str,
    cta: str,
    visual_notes: str = "",
    stem: str = "",
    has_outcome_variable: bool = False,
) -> list[ComplianceViolation]:
    """Return a list of compliance violations found in the script fields.

    Args:
        product: Product line key (auto, medicare, final_expense, aca).
        hook/body/cta/visual_notes: Script fields to check.
        stem: Original stem hook text. When provided, any dollar amount or
              percentage in the script that was NOT in the stem is flagged as
              an invented figure.
    """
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

        # Product-specific banned phrases
        for phrase in product_banned:
            pl = phrase.lower()
            if pl in lower and not _is_negated(lower, pl):
                violations.append(ComplianceViolation(
                    field=field_name,
                    phrase=phrase,
                    reason=f"Banned phrase for {product.upper()} ads",
                ))

        # auto: self-serve model — agent-contact language banned
        if product == "auto":
            for phrase in AUTO_BANNED:
                pl = phrase.lower()
                if pl in lower and not _is_negated(lower, pl):
                    violations.append(ComplianceViolation(
                        field=field_name,
                        phrase=phrase,
                        reason="AUTO is self-serve — agent-contact language contradicts the product",
                    ))

        # medicare/aca/final_expense: lead-gen model — self-serve language banned
        if product in _LEADGEN_PRODUCTS:
            for phrase in LEADGEN_BANNED:
                pl = phrase.lower()
                if pl in lower and not _is_negated(lower, pl):
                    violations.append(ComplianceViolation(
                        field=field_name,
                        phrase=phrase,
                        reason=f"{product.upper()} is lead-gen — self-serve language contradicts the product",
                    ))

        # ACA extra direct-solicitation phrases
        if product == "aca":
            for phrase in BANNED_ACA_EXTRA:
                pl = phrase.lower()
                if pl in lower and not _is_negated(lower, pl):
                    violations.append(ComplianceViolation(
                        field=field_name,
                        phrase=phrase,
                        reason="Direct solicitation banned for ACA ads",
                    ))

        # Insurer-impersonation phrases (all products)
        for phrase in BANNED_INSURER_IMPERSONATION:
            pl = phrase.lower()
            if pl in lower and not _is_negated(lower, pl):
                violations.append(ComplianceViolation(
                    field=field_name,
                    phrase=phrase,
                    reason="Implies we are an insurer, not a comparison tool",
                ))

        # Claims constraint — tool shows price/coverage only
        for phrase in BANNED_CLAIMS:
            pl = phrase.lower()
            if pl in lower and not _is_negated(lower, pl):
                violations.append(ComplianceViolation(
                    field=field_name,
                    phrase=phrase,
                    reason="Claims content banned — tool shows price/coverage quotes only",
                ))

        # Outcome claims — only allowed when stem supplies the outcome figure
        ok, reason = check_outcome(text, has_outcome_variable)
        if not ok:
            phrase = next(p for p in OUTCOME_PHRASES if p.lower() in lower)
            violations.append(ComplianceViolation(
                field=field_name,
                phrase=phrase,
                reason=reason,
            ))

        # Global high-pressure CTA phrases
        for phrase in BANNED_CTA_GLOBAL:
            if phrase.lower() in lower:
                violations.append(ComplianceViolation(
                    field=field_name,
                    phrase=phrase,
                    reason="Globally banned high-pressure CTA phrase",
                ))

    # Invented numbers check — only when a stem is provided
    if stem:
        allowed_numbers = extract_numbers(stem)
        all_script_text = " ".join([hook, body, cta, visual_notes])
        script_numbers = extract_numbers(all_script_text)
        invented = script_numbers - allowed_numbers
        for num in sorted(invented):
            for field_name, text in fields.items():
                if num in extract_numbers(text):
                    violations.append(ComplianceViolation(
                        field=field_name,
                        phrase=num,
                        reason=f"Invented figure not present in stem (allowed: {sorted(allowed_numbers) or 'none'})",
                    ))

    return violations


def is_compliant(
    product: str,
    hook: str,
    body: str,
    cta: str,
    visual_notes: str = "",
    stem: str = "",
    has_outcome_variable: bool = False,
) -> bool:
    return len(check_script(product, hook, body, cta, visual_notes, stem=stem, has_outcome_variable=has_outcome_variable)) == 0
