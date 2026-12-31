"""Prompt templates for stem hook generation and full script expansion."""

PRODUCT_TRUTH: dict[str, str] = {
    "auto": (
        "Free quote comparison. The viewer fills out basic info and gets connected to a licensed "
        "insurance agent who provides quotes from multiple insurers. The viewer does not sign up "
        "directly. No enrollment on the page. CTA is to see your quotes / get matched with an agent."
    ),
    "medicare": (
        "Free plan comparison. The viewer fills out basic info and gets connected to a licensed "
        "Medicare agent who provides plan options. No direct enrollment on the page. "
        "CTA is to see your plan options / get matched with an agent."
    ),
    "final_expense": (
        "Free quote comparison. The viewer fills out basic info and gets connected to a licensed "
        "final expense agent who provides quotes. No direct sign-up on the page. "
        "CTA is to see your quotes / get matched with an agent."
    ),
    "aca": (
        "Free plan comparison. The viewer fills out basic info and gets connected to a licensed "
        "ACA agent who provides plan options. No direct enrollment on the page. "
        "CTA is to see your plan options / get matched with an agent."
    ),
}

SHARED_CONSTRAINTS = """
CLAIMS CONSTRAINT: Do not mention claims, claim speed, claim processing, claim approval, or claim service quality. The comparison tool only shows price and coverage quotes. Focus on price and coverage comparison only.

FABRICATED NUMBER CONSTRAINT: Do not invent any dollar figure, percentage, or time duration that was not provided in the input variables. Do not derive annual figures from monthly inputs (e.g., do not turn "$80/month" into "almost $1,000/year").

PRODUCT TRUTH: This is a free quote comparison tool. The viewer fills out basic info and gets connected to a licensed agent. No direct sign-up or enrollment on the page. The CTA is to see your quotes or get matched with an agent.

NARRATIVE VOICE:
- yapper: first-person only; never open with "A 29-year-old..." or "Meet Maya..."
- drama: hook voice must match body voice; character dialogue is first-person, narrator/V.O. is third-person; never mix without an explicit scene transition
- podcast: two or more speakers in first-person dialogue; no third-person narrator; open mid-conversation; both speakers need reactions, interruptions, and questions — never make one a prop for the other's pitch
- reaction: first-person reaction to a named object or event in the first line; "Look at this..." or "I can't believe..."
"""

FORMAT_DESCRIPTIONS: dict[str, str] = {
    "yapper": (
        "fast-paced talking-head TikTok/Reels style. High energy, direct camera address, "
        "rapid delivery, trending slang acceptable. Visual cuts every 2-3 seconds."
    ),
    "podcast": (
        "conversational podcast-clip style. Two people (host + guest or host monologue) "
        "discussing a relatable problem. Warm, credible, educational tone. Static or mild B-roll."
    ),
    "drama": (
        "short-film mini-drama. Narrative arc with a protagonist facing a problem, "
        "tension/turning point, and resolution. Cinematic visuals, emotional score."
    ),
    "reaction": (
        "reaction-video format. On-screen character reacts with surprise, disbelief, or relief "
        "to a piece of news/information about their insurance. Split-screen or overlay graphics."
    ),
}

PRODUCT_CONTEXT: dict[str, str] = {
    "auto": (
        "auto insurance. Target audience: drivers frustrated with high premiums or bad service. "
        "Key pain points: unexpected rate hikes, confusing policies. "
        "Key benefits: price comparison, coverage comparison, no pressure."
    ),
    "medicare": (
        "Medicare supplemental/Advantage insurance. Target audience: adults 64-67 approaching "
        "or recently on Medicare. Pain points: confusion about Parts A/B/C/D, coverage gaps, "
        "drug costs. Key benefits: extra coverage, dental/vision/hearing, $0 premium plans available."
    ),
    "final_expense": (
        "final expense whole-life insurance. Target audience: adults 50-80 worried about leaving "
        "funeral/burial costs to family. Pain points: not wanting to burden loved ones, fear of "
        "being denied due to health. Key benefits: small affordable premiums, no large medical exam, "
        "guaranteed level premium, cash payout for family."
    ),
    "aca": (
        "ACA (Affordable Care Act) health insurance marketplace plans. Target audience: "
        "self-employed, gig workers, or people between jobs aged 18-64. Pain points: going uninsured, "
        "high COBRA costs, fear of medical bills. Key benefits: income-based subsidies, "
        "preventive care, pre-existing condition coverage."
    ),
}

COMPLIANCE_REMINDERS: dict[str, str] = {
    "aca": (
        "COMPLIANCE: Never say 'guaranteed $0 premium', 'free plan', 'everyone qualifies', "
        "or any phrase implying universal eligibility or zero cost. Subsidies are income-based."
    ),
    "medicare": (
        "COMPLIANCE: Never use 'DM me' as a CTA. Never say 'government is giving away free money', "
        "'guaranteed coverage', or 'switch anytime'. All CTAs must direct to a licensed agent or website."
    ),
    "final_expense": (
        "COMPLIANCE: Never say 'no questions asked', 'guaranteed approval', or 'instant payout'. "
        "Be accurate about underwriting processes."
    ),
    "auto": (
        "COMPLIANCE: Never say 'lowest rates guaranteed', 'we beat any price', or "
        "'price match guarantee'. Savings claims must reflect actual typical customer savings."
    ),
}


def stem_hooks_prompt(product: str, format_: str, n: int = 20) -> str:
    product_ctx = PRODUCT_CONTEXT[product]
    format_desc = FORMAT_DESCRIPTIONS[format_]
    compliance = COMPLIANCE_REMINDERS[product]
    truth = PRODUCT_TRUTH[product]

    return f"""You are an expert direct-response ad copywriter specializing in insurance advertising.

PRODUCT TRUTH: {truth}
{SHARED_CONSTRAINTS}
Generate exactly {n} unique "stem hooks" for a {format_} ad about {product_ctx}

Ad format: {format_desc}

Each stem hook is 1-2 sentences that establish:
- CHARACTER: who the protagonist is (be specific — age, job, situation)
- SITUATION: the exact moment/problem they're facing (rate hikes or confusing policies only — no claim situations)
- EMOTION: what they're feeling right now

{compliance}

Output ONLY a numbered list 1-{n}. No headers, no explanations, no extra text.
Each item on its own line. Example format:
1. A 52-year-old truck driver just got his renewal and his premium jumped $180/month — he's sitting in his cab staring at the letter, feeling sick.
2. ...
"""


def full_script_prompt(product: str, format_: str, stem: str) -> str:
    product_ctx = PRODUCT_CONTEXT[product]
    format_desc = FORMAT_DESCRIPTIONS[format_]
    compliance = COMPLIANCE_REMINDERS[product]
    truth = PRODUCT_TRUTH[product]

    return f"""You are an expert direct-response ad copywriter specializing in insurance advertising.

PRODUCT TRUTH: {truth}
{SHARED_CONSTRAINTS}
Expand the following stem hook into a complete {format_} ad script about {product_ctx}

Ad format: {format_desc}

STEM HOOK:
{stem}

{compliance}

Write the full script and return ONLY valid JSON with exactly these fields:
{{
  "hook": "The opening 1-3 sentences — the stem hook expanded into a punchy on-screen opener",
  "body": "The main script body — dialogue, narration, or scene description appropriate for the format. 150-250 words.",
  "cta": "The call-to-action line(s) — specific, actionable, compliant",
  "visual_notes": "Brief director/editor notes: shot types, text overlays, pacing, music mood, any key visuals"
}}

Return ONLY the JSON object. No markdown fences, no extra text.
"""
