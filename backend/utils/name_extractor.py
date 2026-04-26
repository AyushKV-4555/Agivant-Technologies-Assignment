import re
from pydantic import BaseModel, Field
from backend.utils.pdf_extractor import extract_text_from_pdf
from backend.utils.llm import llm


# ---------- Pydantic Schema ----------
class MarriageNames(BaseModel):
    husband_name: str = Field(default="")
    wife_name: str = Field(default="")


# ---------- CLEAN TEXT ----------
def clean_text(text):
    text = text.replace("\n", " ")
    text = re.sub(r"\s+", " ", text)  # It replaces multiple spaces (or tabs) with a single space.
    return text.strip()


# ---------- MAIN FUNCTION ----------
def extract_names_from_pdf(file_path):

    text = extract_text_from_pdf(file_path)

    if not text:
        print("No text extracted")
        return {"husband_name": "", "wife_name": ""}

    text = clean_text(text)

    print("\n--- RAW TEXT ---\n")
    print(text[:500])  # debug


    # ---------- PROMPT ----------
    prompt = f"""
You are an expert in understanding Indian marriage certificates.

Your task:
Identify the names of the two people who got married.

STRICT RULES:
- One is husband, one is wife
- Use strong signals only:
    - "Bride", "Wife" → female
    - "Groom", "Husband" → male
- If labels are missing:
    - infer from sentence like "X married Y"
- Ignore:
    - father's names (S/o, D/o, W/o)
    - addresses
    - registrar names

CRITICAL:
- Do NOT guess
- If unsure, return empty string

Return JSON ONLY.
Document:
{text}
"""


    # ---------- STRUCTURED OUTPUT ----------
    try:
        structured_llm = llm.with_structured_output(MarriageNames)
        result = structured_llm.invoke(prompt)

        return {
            "husband_name": result.husband_name.strip(),
            "wife_name": result.wife_name.strip()
        }

    except Exception as e:
        print("Structured parsing failed:", str(e))
        return {"husband_name": "", "wife_name": ""}