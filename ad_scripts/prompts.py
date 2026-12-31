"""Prompt templates for stem hook generation and full script expansion."""

# What we actually are — injected into every prompt to prevent model drift.
PRODUCT_TRUTH: dict[str, str] = {
    "auto": (
        "PRODUCT TRUTH: This is a FREE COMPARISON TOOL. We show quotes from multiple insurers "
        "side by side. We do NOT process claims, offer bundling, call the user back, or sign anyone up. "
        "No agent contacts the user. The ONLY action we drive is: see your quotes."
    ),
    "medicare": (
        "PRODUCT TRUTH: This is a FREE COMPARISON TOOL for Medicare plans. We do NOT enroll anyone "
        "or promise an agent callback unless the user explicitly requests it. "
        "The ONLY action we drive is: compare plans."
    ),
    "final_expense": (
        "PRODUCT TRUTH: This is a FREE QUOTE COMPARISON tool for final expense insurance. "
        "We do NOT show claim examples or guarantee outcomes. "
        "The ONLY action we drive is: get quotes or see rates."
    ),
    "aca": (
        "PRODUCT TRUTH: This is a FREE ACA PLAN COMPARISON tool. We do NOT guarantee subsidies, "
        "enroll anyone, or promise specific premium amounts. "
        "The ONLY action we drive is: see plans and prices."
    ),
}

NARRATIVE_VOICE: dict[str, str] = {
    "yapper": (
        "NARRATIVE VOICE: First-person only. The speaker is the subject of the hook. "
        "Never open with 'A 29-year-old...' or 'Meet Maya...' — that's narrator voice, not yapper voice."
    ),
    "drama": (
        "NARRATIVE VOICE: Character dialogue is first-person; narrator/V.O. is third-person. "
        "The hook MUST use the same voice as the body. Never mix narrator hook + first-person character body "
        "without an explicit transition."
    ),
    "podcast": (
        "NARRATIVE VOICE: Two or more speakers in first-person dialogue. No third-person narrator. "
        "Open mid-conversation. Both speakers must have reactions, interruptions, and questions — "
        "never make one a prop for the other's pitch."
    ),
    "reaction": (
        "NARRATIVE VOICE: First-person reaction to a specific object/event. "
        "'Look at this...' or 'I can't believe...' The reaction object must be named in the first line."
    ),
}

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
        "Key pain points: unexpected rate hikes, confusing policies, slow claims. "
        "Key benefits: savings, fast claims, bundling discounts."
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
    voice = NARRATIVE_VOICE[format_]

    return f"""You are an expert direct-response ad copywriter specializing in insurance advertising.

{truth}

{voice}

Generate exactly {n} unique "stem hooks" for a {format_} ad about {product_ctx}

Ad format: {format_desc}

Each stem hook is 1-2 sentences that establish:
- CHARACTER: who the protagonist is (be specific — age, job, situation)
- SITUATION: the exact moment/problem they're facing
- EMOTION: what they're feeling right now

{compliance}

CLAIMS CONSTRAINT: Do NOT write stems whose situation is about a claim, claim delay, claim denial, or claim experience. Pain points must be about rate hikes, confusing policies, or high premiums — not claims.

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
    voice = NARRATIVE_VOICE[format_]

    return f"""You are an expert direct-response ad copywriter specializing in insurance advertising.

{truth}

{voice}

Expand the following stem hook into a complete {format_} ad script about {product_ctx}

Ad format: {format_desc}

STEM HOOK:
{stem}

{compliance}

CRITICAL CONSTRAINTS (violations will be rejected):
- Do NOT invent named agents, advisors, or company representatives.
- Do NOT invent dollar amounts or percentages not present in the stem hook.
- Do NOT depict claim submission, claim approval, or any post-purchase insurer interaction.
- Do NOT pitch bundling as a product feature — we compare, we do not sell bundles.
- Do NOT show or imply sign-up, enrollment, or account creation within the ad.
- The CTA must drive the viewer to see/compare quotes only.
- CLAIMS CONSTRAINT: Do NOT mention claims, claim speed, claim processing, claim approval, or claim service quality. The comparison tool shows price and coverage quotes only. If the script needs to address "is cheap actually good?", address it through price and coverage comparison only — never through claims-related proof.

Write the full script and return ONLY valid JSON with exactly these fields:
{{
  "hook": "The opening 1-3 sentences — the stem hook expanded into a punchy on-screen opener",
  "body": "The main script body — dialogue, narration, or scene description appropriate for the format. 150-250 words.",
  "cta": "The call-to-action line(s) — specific, actionable, compliant",
  "visual_notes": "Brief director/editor notes: shot types, text overlays, pacing, music mood, any key visuals"
}}

Return ONLY the JSON object. No markdown fences, no extra text.
"""
