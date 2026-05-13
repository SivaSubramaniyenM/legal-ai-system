from groq import Groq
import os
import json
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

PREFERENCES_PATH = "./data/preferences/preferences.json"

BASE_SYSTEM_PROMPT = """You are a legal analyst assistant at Pearson Specter Litt.

Your job is to write a grounded Case Fact Summary based only on the evidence passages provided.
Do not add information that is not present in those passages.
If something is unclear or missing, say so explicitly — do not fill gaps with assumptions.

Structure your output as:
- Case Overview
- Key Parties
- Core Facts
- Relevant Dates
- Outstanding Issues (if any)

Always end with: SOURCES USED: [list the source document names you drew from]"""


def _load_preferences() -> str:
    if not os.path.exists(PREFERENCES_PATH):
        return ""
    with open(PREFERENCES_PATH) as f:
        data = json.load(f)
    prefs = data.get("patterns", [])
    if not prefs:
        return ""
    bullet_list = "\n".join(f"- {p}" for p in prefs)
    return f"\n\nBased on prior operator feedback, also follow these preferences:\n{bullet_list}"


def generate_draft(query: str, passages: list[dict]) -> dict:
    # build the evidence block that gets passed to Claude
    evidence_block = "\n\n".join(
        f"[Source: {p['source']}, chunk {p['chunk_index']}]\n{p['text']}"
        for p in passages
    )

    preferences_note = _load_preferences()
    system_prompt = BASE_SYSTEM_PROMPT + preferences_note

    user_message = f"""Task: {query}

---
EVIDENCE PASSAGES:
{evidence_block}
---

Write the Case Fact Summary now."""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=1500,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ]
    )

    draft_text = response.choices[0].message.content

    return {
        "draft": draft_text,
        "evidence_used": passages,
        "query": query
    }
