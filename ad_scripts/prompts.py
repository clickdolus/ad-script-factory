"""Prompt templates for stem hook generation and full script expansion."""

# Aliases accepted by the CLI and prompt functions.
# Maps any user-facing name → canonical internal name.
FORMAT_ALIASES: dict[str, str] = {
    "yapper": "yapper",
    "yapper10": "yapper_ten_beat",
    "yapper_ten_beat": "yapper_ten_beat",
    "podcast": "podcast",
    "drama": "drama",
    "reaction": "reaction",
}

YAPPER_TEN_BEAT_PROMPT = """
You are writing a Yapper ten-beat ad script. A Yapper is a first-person, conversational monologue
where one person talks to camera like they're sending a voice memo to a friend.

STRUCTURE (use only the beats the story supports — never invent facts to fill a beat):
1. HOOK — first-person, pattern interrupt, names the situation in 1-2 sentences
2. INCIDENT — the specific thing that happened (a renewal letter, a quote, a conversation)
3. TURNING POINT — the moment it clicked ("so I stopped guessing and started looking")
4. EXPLANATION — what you discovered (what the comparison showed, what you didn't know before)
5. PRODUCT DISCOVERY — how you found the comparison tool (natural, not a pitch)
6. RESEARCH — what you compared (price, coverage, multiple insurers side by side)
7. DECISION — what you chose and why ("I compared and made the call myself")
8. LATER PROGRESS — only if supported by input variables; otherwise skip this beat entirely
9. CTA — single action: "see your quotes side by side — free, no calls, no sign-up"

HARD RULES:
- First-person "I" throughout. Never open with "A 29-year-old..." or "Meet Maya..."
- Conversational rhythm: short sentences, natural pauses, "look," "here's the thing," "so I..."
- Read every line aloud in your head before output — if it sounds like a brochure, rewrite it
"""

PSYCHOLOGY_LEVER = """
Before writing, identify the primary Life-Force 8 driver for this script:
- survival / health / freedom from pain / comfort / care for loved ones /
  social approval / superiority / freedom from fear
Name it in the outline. Every beat should pull toward that driver.
Use the Means-End Chain: surface feature (comparison tool) must connect to
an end value (not feeling like a sucker / protecting your family / sleeping
at night). Never leave the feature dangling without its end value.
Use extreme specificity: concrete numbers ("$70/month"), concrete situations
("page four of the renewal letter"), concrete emotions ("jaw tight").
Battle human inertia: name the reason the viewer hasn't looked yet ("I've
been with the same company for years") and offer a small first step.
"""

CASHVERTISING_GUARDRAIL = """
CASHVERTISING vs. STEFAN VOICE — HARD GUARDRAIL:
Cashvertising governs WHAT you say (psychological levers: Life-Force 8, Means-End Chain, extreme specificity, inertia battle, social proof, fear/inoculation).
StefanBrain governs HOW you say it (first-person conversational voice, human situation, outline-first structure, format-specific rhythm).

NEVER let Cashvertising mechanics turn the script into a 2009 direct-mail sales letter or a TV commercial voiceover.

BANNED TONE PATTERNS (if any appear, rewrite the line in Stefan voice):
- "Attention: Are you tired of...?"
- "Discover the secret that insurance companies don't want you to know!"
- "Finally! A tool that..."
- "Imagine waking up to..."
- "Don't miss out on this once-in-a-lifetime..."
- "Act now!" / "Limited time!" / "Hurry!"
- Exclamation-heavy hype ("Save BIG today!!")
- Third-person narrator describing "the consumer" or "drivers like you"
- Stacked benefit bullets ("Save money! Save time! Save stress!")
- Any sentence that sounds like a billboard, a press release, or a radio announcer

ALLOWED CASHVERTISING MECHANICS (keep these, expressed in Stefan voice):
- Concrete numbers and details instead of vague claims ("$70/month", "page four of the letter")
- Naming the Life-Force driver through the situation, not through a slogan
- Naming the viewer's inertia ("I've been with the same company for years")
- Means-End bridge in plain speech ("so I'm not stuck guessing next renewal")
- One clear CTA, framed as a small first step
- Recognizing a real emotion (feeling like a sucker, jaw tight, relief)

SELF-CHECK BEFORE OUTPUT:
1. Read the hook aloud. Does it sound like a real person talking to a friend, or like an ad?
2. Read the CTA aloud. Is it one simple action, or a hype close?
3. Does any line use a banned tone pattern? If yes, rewrite it in first-person conversational speech.
4. Would the speaker actually say this out loud in a kitchen, car, or parking lot? If not, rewrite.
"""

VISUAL_NOTES_RULE = """
VISUAL NOTES RULES:
- Match the emotional tone of the script: a quiet, grounded body gets quiet, grounded visuals — not a high-energy cut-fest.
- Follow the format's visual style (yapper = handheld talking-head, fast cuts; yapper_ten_beat = slower conversational pace, voice-memo rhythm; podcast = static or mild B-roll; drama = cinematic; reaction = split-screen/overlay).
- TEXT OVERLAYS follow the same no-hype rule as spoken copy. Banned on screen: "ACT NOW!", "SAVE BIG TODAY!!", "LIMITED TIME!", "DON'T MISS OUT!", exclamation-heavy stacked bullets. Allowed: factual callouts ("free", "no sign-up", "no calls") and concrete details ("page four", a dollar figure from the stem).
- One overlay per key point. No stacked benefit bullets on screen.
- No insurer logos, no insurance-settlement or adjustment scenes, no sign-up screens.
"""

LATER_PROGRESS_RULE = """
LATER PROGRESS BEAT:
- Include this beat ONLY if the input variables include a post-switch outcome figure
  (e.g. "now paying $X/month", "saving $Y/month after switching").
- If the input includes that figure, write the beat using EXACTLY that figure.
- If the input does NOT include it, skip the beat entirely. Do not invent an outcome.
- Never derive an annual figure from a monthly one (no $70/month -> $840/year).
- This applies to ALL voices in the script — character dialogue, V.O., narrator.
  A character cannot say "since I switched, it's been great" or imply a savings
  outcome if no outcome figure was supplied. If a secondary character references
  their own rate, keep it as the stem-supplied comparison figure only.
"""

PRODUCT_TRUTH: dict[str, str] = {
    "auto": (
        "Free comparison tool. Shows quotes from multiple insurers side by side. "
        "NO agents call back. NO sign-up. The viewer compares and decides themselves. "
        "CTA is to see your quotes."
    ),
    "medicare": (
        "Free plan comparison. The viewer fills out basic info and gets connected to a licensed "
        "Medicare agent who provides plan options. No direct enrollment on the page. "
        "CTA is to get matched with a licensed agent."
    ),
    "final_expense": (
        "Free quote comparison. The viewer fills out basic info and gets connected to a licensed "
        "final expense agent who provides quotes. No direct sign-up on the page. "
        "CTA is to get matched with a licensed agent."
    ),
    "aca": (
        "Free plan comparison. The viewer fills out basic info and gets connected to a licensed "
        "ACA agent who provides plan options. No direct enrollment on the page. "
        "CTA is to get matched with a licensed agent."
    ),
}

SHARED_CONSTRAINTS = """
CLAIMS CONSTRAINT: Do not mention claims, claim speed, claim processing, claim approval, or claim service quality. The comparison tool only shows price and coverage quotes. Focus on price and coverage comparison only.

FABRICATED NUMBER CONSTRAINT: Do not invent any dollar figure, percentage, or time duration that was not provided in the input variables. Do not derive annual figures from monthly inputs (e.g., do not turn "$80/month" into "almost $1,000/year").

PRODUCT TRUTH: Refer to the product truth above. Do not invent features, flows, or agent interactions that are not described there.

NARRATIVE VOICE:
- yapper: first-person only; never open with "A 29-year-old..." or "Meet Maya..."
- drama: if the body uses scene headings (INT./EXT.) and character dialogue, the hook MUST match that format — either a scene description cold open ("EXT. DRIVEWAY — DUSK. A renewal letter sits on the tailgate.") or a line of in-scene dialogue. NEVER open with a first-person talking-head monologue ("I'm a 44-year-old...") when the body is screenplay format — that is a Yapper hook on a Drama body and is forbidden. The hook and body must use the same narrative mode throughout.
- podcast: two or more speakers in first-person dialogue; no third-person narrator; open mid-conversation; both speakers need reactions, interruptions, and questions — never make one a prop for the other's pitch
- reaction: first-person reaction to a named object or event in the first line; "Look at this..." or "I can't believe..."
"""

FORMAT_DESCRIPTIONS: dict[str, str] = {
    "yapper": (
        "fast-paced talking-head TikTok/Reels style. High energy, direct camera address, "
        "rapid delivery, trending slang acceptable. Visual cuts every 2-3 seconds."
    ),
    "yapper_ten_beat": (
        "first-person monologue, talking-to-camera style (Yapper format). "
        "Ten narrative beats, 45-90 seconds. Conversational voice-memo rhythm — "
        "short sentences, natural pauses, no brochure language."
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
        "'price match guarantee'. Savings claims must reflect actual typical customer savings. "
        "CTA REQUIREMENT: The CTA must include 'quotes from multiple insurers side by side', "
        "'free', and 'no sign-up' (or equivalent no-commitment language). No agent language."
    ),
}


def stem_hooks_prompt(product: str, format_: str, n: int = 20) -> str:
    resolved = FORMAT_ALIASES.get(format_, format_)
    product_ctx = PRODUCT_CONTEXT[product]
    format_desc = FORMAT_DESCRIPTIONS[resolved]
    compliance = COMPLIANCE_REMINDERS[product]
    truth = PRODUCT_TRUTH[product]

    return f"""You are an expert direct-response ad copywriter specializing in insurance advertising.

PRODUCT TRUTH: {truth}
{SHARED_CONSTRAINTS}
{CASHVERTISING_GUARDRAIL}
{PSYCHOLOGY_LEVER}
Generate exactly {n} unique "stem hooks" for a {resolved} ad about {product_ctx}

Ad format: {format_desc}

Each stem hook is 1-2 sentences that establish:
- CHARACTER: who the protagonist is (be specific — age, job, situation)
- SITUATION: the exact moment/problem they're facing (rate hikes or confusing policies only — no claim situations)
- EMOTION: what they're feeling right now

{compliance}

Return ONLY a valid JSON array — no markdown fences, no extra text.
Each element has exactly these fields:
{{
  "index": <1-{n}>,
  "stem": "<1-2 sentence stem hook>",
  "life_force_driver": "<single LF8 label, e.g. freedom from fear>",
  "means_end_bridge": "<feature> -> <end value>",
  "inertia": "<one sentence naming why the viewer hasn\\'t acted yet>"
}}
"""


def full_script_prompt(
    product: str,
    format_: str,
    stem: str,
    life_force_driver: str = "",
    means_end_bridge: str = "",
    inertia: str = "",
) -> str:
    resolved = FORMAT_ALIASES.get(format_, format_)
    product_ctx = PRODUCT_CONTEXT[product]
    compliance = COMPLIANCE_REMINDERS[product]
    truth = PRODUCT_TRUTH[product]

    psych_context = ""
    if life_force_driver or means_end_bridge or inertia:
        parts = []
        if life_force_driver:
            parts.append(f"Life-Force driver: {life_force_driver}")
        if means_end_bridge:
            parts.append(f"Means-end bridge: {means_end_bridge}")
        if inertia:
            parts.append(f"Inertia to name: {inertia}")
        psych_context = "PSYCHOLOGY CONTEXT (from outline stage — use these in every beat):\n" + "\n".join(parts) + "\n"

    if resolved == "yapper_ten_beat":
        return f"""You are an expert direct-response ad copywriter specializing in insurance advertising.

PRODUCT TRUTH: {truth}
{SHARED_CONSTRAINTS}
{CASHVERTISING_GUARDRAIL}
{PSYCHOLOGY_LEVER}
{YAPPER_TEN_BEAT_PROMPT}
{LATER_PROGRESS_RULE}
Expand the following stem hook into a complete Yapper ten-beat ad script about {product_ctx}

{psych_context}STEM HOOK:
{stem}

{compliance}

{VISUAL_NOTES_RULE}
Write the full script and return ONLY valid JSON with exactly these fields:
{{
  "hook": "Beat 1 — first-person hook, pattern interrupt, 1-2 sentences",
  "body": "Beats 2-8 as a single flowing monologue. 200-350 words. Each beat flows naturally into the next — no headers or beat labels in the output.",
  "cta": "Beat 9 — single CTA line: see quotes from multiple insurers side by side, free, no sign-up",
  "visual_notes": "Director/editor notes: shot type, pacing, music mood, and text overlay callouts (follow VISUAL NOTES RULES above)"
}}

Return ONLY the JSON object. No markdown fences, no extra text.
"""

    format_desc = FORMAT_DESCRIPTIONS[resolved]
    return f"""You are an expert direct-response ad copywriter specializing in insurance advertising.

PRODUCT TRUTH: {truth}
{SHARED_CONSTRAINTS}
{CASHVERTISING_GUARDRAIL}
{PSYCHOLOGY_LEVER}
Expand the following stem hook into a complete {resolved} ad script about {product_ctx}

Ad format: {format_desc}

{psych_context}STEM HOOK:
{stem}

{compliance}

{VISUAL_NOTES_RULE}
Write the full script and return ONLY valid JSON with exactly these fields:
{{
  "hook": "The opening 1-3 sentences — the stem hook expanded into a punchy on-screen opener",
  "body": "The main script body — dialogue, narration, or scene description appropriate for the format. 150-250 words.",
  "cta": "The call-to-action line(s) — specific, actionable, compliant",
  "visual_notes": "Director/editor notes: shot types, pacing, music mood, and text overlay callouts (follow VISUAL NOTES RULES above)"
}}

Return ONLY the JSON object. No markdown fences, no extra text.
"""
