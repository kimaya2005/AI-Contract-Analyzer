import spacy
from PyPDF2 import PdfReader
from collections import Counter

nlp = spacy.load("en_core_web_sm")

risk_words = [
    "penalty",
    "non-refundable",
    "automatic renewal",
    "termination without notice",
    "unlimited liability"
]

clauses_keywords = {
    "Payment Terms": ["payment", "fee", "amount"],
    "Termination Clause": ["terminate", "termination"],
    "Confidentiality": ["confidential", "non disclosure", "nda"],
    "Liability": ["liability", "responsible"],
}

def extract_text(file_path):
    text = ""
    if file_path.endswith(".pdf"):
        reader = PdfReader(file_path)
        for page in reader.pages:
            content = page.extract_text()
            if content:
                text += content
    else:
        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read()
    return text.lower()


# 🔐 Digital signature detection
def check_digital_signature(file_path):
    try:
        reader = PdfReader(file_path)
        root = reader.trailer["/Root"]

        if "/AcroForm" in root:
            form = root["/AcroForm"]

            if "/Fields" in form:
                for field in form["/Fields"]:
                    field_obj = field.get_object()
                    if field_obj.get("/FT") == "/Sig":
                        return "Digitally Signed ✅"

        return "Not Digitally Signed ⚠"
    except:
        return "Signature check unavailable"


def analyze_contract(file_path):
    text = extract_text(file_path)
    doc = nlp(text)

    detected_clauses = []
    clause_counter = Counter()

    risky_sentences = []
    risk_count = 0

    # clause detection
    for clause, words in clauses_keywords.items():
        for w in words:
            if w in text:
                detected_clauses.append(clause)
                clause_counter[clause] += text.count(w)
                break

    # risk detection
    for sent in doc.sents:
        for word in risk_words:
            if word in sent.text:
                highlighted = sent.text.replace(
                    word,
                    f"<b style='color:red'>{word}</b>"
                )
                risky_sentences.append(highlighted.strip())
                risk_count += 1
                break

    # risk level
    if risk_count >= 3:
        risk_level = "HIGH"
    elif risk_count >= 1:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    # risk score
    risk_score = min(risk_count * 30, 100)

    # summary (first 2 sentences)
    sentences = list(doc.sents)
    summary = " ".join([s.text for s in sentences[:2]])

    # digital signature check
    signature_status = check_digital_signature(file_path)

    return {
        "risk": risk_level,
        "risk_score": risk_score,
        "clauses": detected_clauses,
        "clause_count": dict(clause_counter),
        "risky_lines": risky_sentences,
        "summary": summary,
        "signature": signature_status
    }
  
