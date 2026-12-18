import json
from app.utils.gemini_client import get_gemini_client

client = get_gemini_client()

def analyze_time_complexity(code, problem, language):
    prompt = f"""
You are a DSA expert.

Analyze the following code and determine:
1. Time Complexity used by the code
2. Best possible time complexity for this problem

Respond ONLY in valid JSON. No markdown.
    
JSON format:
{{
  "used": "O(...)",
  "best": "O(...)",
  "explanation": "short explanation"
}}

Problem:
{problem}

Language:
{language}

Code:
{code}
"""

    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=prompt,
    )

    raw = (response.text or "").strip()
    raw = raw.replace("```json", "").replace("```", "").strip()

    try:
        return json.loads(raw)   
    except Exception as e:
        return {
            "used": "Unknown",
            "best": "Unknown",
            "explanation": f"AI parsing failed: {str(e)}"
        }







