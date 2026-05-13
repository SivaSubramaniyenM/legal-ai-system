from groq import Groq
import difflib
import json
import os
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
PREFERENCES_PATH = "./data/preferences/preferences.json"


def capture_diff(original: str, edited: str) -> str:
    diff_lines = list(difflib.unified_diff(
        original.splitlines(),
        edited.splitlines(),
        lineterm="",
        n=2
    ))
    return "\n".join(diff_lines)


def extract_pattern_from_edit(original: str, edited: str) -> str | None:
    diff = capture_diff(original, edited)
    if not diff.strip():
        return None

    prompt = f"""An operator reviewed an AI-generated legal draft and made edits.

Original draft:
{original}

Edited draft:
{edited}

Diff:
{diff}

In one concise sentence, describe what the operator preferred differently — as a reusable writing instruction.
Example: "Use bullet points instead of paragraphs for key facts."
Only output the instruction sentence, nothing else."""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=100,
        messages=[{"role": "user", "content": prompt}]
    )

    return response.choices[0].message.content.strip()


def save_preference(pattern: str):
    data = {"patterns": []}
    if os.path.exists(PREFERENCES_PATH):
        with open(PREFERENCES_PATH) as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError:
                pass

    # avoid duplicates that say basically the same thing
    if pattern not in data["patterns"]:
        data["patterns"].append(pattern)

    with open(PREFERENCES_PATH, "w") as f:
        json.dump(data, f, indent=2)

    print(f"[edit_loop] preference saved: {pattern}")


def process_operator_edit(original_draft: str, edited_draft: str):
    pattern = extract_pattern_from_edit(original_draft, edited_draft)
    if pattern:
        save_preference(pattern)
        return {"status": "learned", "pattern": pattern}
    return {"status": "no_change_detected"}
