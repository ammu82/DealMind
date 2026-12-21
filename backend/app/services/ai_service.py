
import os
import json

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

client = Groq(api_key=api_key)


def extract_deal_insights(transcript: str):
    prompt = f"""
    Analyze this sales call transcript.

    Extract:
    1. Customer objections
    2. Competitors mentioned
    3. Stakeholder concerns
    4. Pricing discussions
    5. AI summary
    6. Deal risk level (Low, Medium, High)
    7. Recommended sales strategy

    Return only valid JSON with these keys:
    objections, competitors, stakeholder_concerns,
    pricing_discussion, ai_summary, risk_level,
    recommended_strategy

    Transcript:
    {transcript}
    """

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2
    )

    result = response.choices[0].message.content

    return json.loads(result)
