import re


# These are the fields we try to extract from every document.
# Anything we can't find is left as None — we don't guess.
FIELD_PATTERNS = {
    "case_number":   r"(?:case\s*(?:no|number|#)[:\s]*)([\w\-\/]+)",
    "case_title":    r"(?:in the matter of|re:|case title)[:\s]*(.+)",
    "date":          r"\b(\d{1,2}[\/\-]\d{1,2}[\/\-]\d{2,4}|\w+ \d{1,2},\s*\d{4})\b",
    "parties":       r"(?:between|plaintiff|defendant|petitioner|respondent)[:\s]*(.+)",
    "court":         r"(?:court|tribunal|bench)[:\s]*(.+)",
    "judge":         r"(?:hon(?:orable)?\.?\s+judge|before)[:\s]*(.+)",
    "summary_hint":  r"(?:facts?|summary|background|overview)[:\s]*(.+)",
}


def structure_document(extracted: dict) -> dict:
    text = extracted.get("raw_text", "")
    fields = {}

    for field, pattern in FIELD_PATTERNS.items():
        match = re.search(pattern, text, re.IGNORECASE)
        fields[field] = match.group(1).strip() if match else None

    # clean up multi-line captures
    for k, v in fields.items():
        if v:
            fields[k] = v.split("\n")[0].strip()

    return {
        "source": extracted.get("source"),
        "extraction_method": extracted.get("extraction_method"),
        "raw_text": text,
        "structured_fields": fields
    }
