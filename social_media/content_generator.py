"""
Social media content generator using the Claude API.
Generates a full month (30 posts) of authentic, branded content for Legacy Mechanical
in a single API call with structured JSON output.
"""

import json
import os
import anthropic


CONTENT_SCHEMA = {
    "type": "object",
    "properties": {
        "posts": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "integer"},
                    "category": {
                        "type": "string",
                        "enum": [
                            "Service Highlight",
                            "Educational Tip",
                            "Customer Testimonial",
                            "Seasonal / Promotional",
                            "Emergency Service",
                            "Company Culture",
                        ],
                    },
                    "headline": {"type": "string"},
                    "caption": {"type": "string"},
                    "hashtags": {
                        "type": "array",
                        "items": {"type": "string"},
                    },
                    "cta": {"type": "string"},
                    "best_day": {"type": "string"},
                    "best_time": {"type": "string"},
                    "template": {
                        "type": "string",
                        "enum": ["service", "tip", "testimonial", "promo"],
                    },
                    "platform": {"type": "string"},
                    "image_description": {"type": "string"},
                },
                "required": [
                    "id", "category", "headline", "caption", "hashtags",
                    "cta", "best_day", "best_time", "template", "platform",
                    "image_description",
                ],
                "additionalProperties": False,
            },
        }
    },
    "required": ["posts"],
    "additionalProperties": False,
}


def _build_prompt(company: dict) -> str:
    testimonials = "\n".join(
        f'  - "{t["text"]}" — {t["author"]}'
        for t in company["real_testimonials"]
    )
    services = ", ".join(company["services"][:10])
    areas = ", ".join(company["service_areas"][:6])

    return f"""You are a top-tier social media strategist specializing in home-services businesses.
Create a FULL MONTH (30 posts) of social media content for a local HVAC and plumbing company.

=== COMPANY PROFILE ===
Name: {company["name"]} ({company["legal_name"]})
Location: {company["address"]}, {company["city"]}, {company["state"]}
Phone: {company["phone"]}
Website: {company["website"]}
Owner: {company["owner_name"]} (also has a tech named Chris)
In Business: {company["founded_years_ago"]}+ years
Type: Family-owned, American Standard authorized dealer
Google Rating: {company["google_rating"]} stars ({company["review_count"]} reviews)
Services: {services}
Service Areas: {areas}

Key Differentiators (USE THESE):
- No-pressure, upfront pricing — Jake is known for honesty
- 24/7/365 emergency availability
- Family-run, not a big chain
- 25+ years serving Hamilton County
- 5-star reputation, neighbors trust neighbors

Real customer quotes (use in testimonial posts verbatim or paraphrased):
{testimonials}

Current social gap: Only 171 Facebook likes and 846 Instagram followers for a 25-year company.
The goal is to build TRUST and LOCAL AWARENESS in Hamilton County.

=== POST DISTRIBUTION (EXACTLY 30 POSTS) ===
- 8 Service Highlight posts (what they do, how they help)
- 7 Educational Tip posts (HVAC/plumbing knowledge homeowners need)
- 5 Customer Testimonial posts (use real quotes, feel authentic)
- 4 Seasonal/Promotional posts (it's April/spring — summer AC prep season)
- 3 Emergency Service posts (24/7 availability, urgency)
- 3 Company Culture posts (family business, local pride, meet Jake/Chris)

=== WRITING GUIDELINES ===
- Voice: Friendly, LOCAL, trustworthy. Like a neighbor recommending someone, not a salesperson.
- Never use corporate speak or generic copy
- Hamilton County homeowners are educated, value quality over price, care about local businesses
- Include seasonal relevance (spring → summer AC prep, allergies, humidity)
- Mix short punchy captions (50 words) with longer storytelling captions (150-200 words)
- Use emojis sparingly but effectively (1-3 per post max)
- Every post needs a SPECIFIC, actionable CTA (call, DM, visit website, schedule, etc.)

=== HASHTAG STRATEGY ===
Per post: 8-12 hashtags mixing:
- Local: #Noblesville #CarmelIN #FishersIN #WestfieldIN #HamiltonCounty #NoblesvilleIN
- Industry: #HVAC #HomeComfort #AirConditioning #Plumbing #HeatingAndCooling
- Lifestyle: #HomeOwner #HomeImprovement #IndianaSummer #SpringHome
- Brand: #LegacyMechanical #LegacyHVAC

=== OUTPUT FORMAT ===
Return EXACTLY 30 posts as a JSON object matching the schema.
For each post:
- id: 1 through 30
- category: exact category name from list above
- headline: bold hook line (max 10 words)
- caption: full post text (ready to copy-paste, include emojis)
- hashtags: array of 8-12 strings (include the # symbol)
- cta: specific call to action sentence
- best_day: best day of week to post (Monday through Sunday)
- best_time: best time like "7:00 AM", "12:00 PM", "6:00 PM"
- template: one of service / tip / testimonial / promo
- platform: "Instagram", "Facebook", or "Both"
- image_description: brief description of what the visual asset should show (for our design team)

Make every post feel AUTHENTIC, LOCAL, and GENUINELY HELPFUL to Hamilton County homeowners.
These posts should make someone say "I need to call Legacy Mechanical" without feeling sold to."""


def generate_monthly_content(company: dict) -> list[dict]:
    """
    Call Claude API once to generate all 30 posts for the month.
    Returns a list of post dicts.
    """
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "ANTHROPIC_API_KEY is not set. "
            "Copy .env.example to .env and add your key."
        )

    client = anthropic.Anthropic(api_key=api_key)
    prompt = _build_prompt(company)

    print("  Calling Claude API (claude-opus-4-6) to generate 30 posts...")
    print("  Using adaptive thinking + structured JSON output...")

    # Use streaming to handle the large output without timeout
    with client.messages.stream(
        model="claude-opus-4-6",
        max_tokens=16000,
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        final = stream.get_final_message()

    # Extract JSON from the response
    text_block = next(
        (b for b in final.content if b.type == "text"), None
    )
    if not text_block:
        raise ValueError("Claude did not return a text block with posts.")

    raw = text_block.text.strip()
    # Strip markdown code fences if present
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()
    data = json.loads(raw)
    posts = data.get("posts", [])

    print(f"  ✓ Generated {len(posts)} posts successfully.")
    return posts
