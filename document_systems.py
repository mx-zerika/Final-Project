import json
import re
import hashlib
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MATERIALS_DIR = PROJECT_ROOT / "data" / "materials"
MATERIALS_INDEX = MATERIALS_DIR / "materials.json"
SUPPORTED_FORMATS = {".txt", ".docx", ".pdf"}

def ensure_material_storage():
    MATERIALS_DIR.mkdir(parents=True, exist_ok=True)

    if not MATERIALS_INDEX.exists():
        MATERIALS_INDEX.write_text(
        json.dumps([], indent=4),
        encoding="utf-8"
        )

def load_material_index():
    ensure_material_storage()

    try:
        return json.loads(
            MATERIALS_INDEX.read_text(encoding="utf-8")
        )
    except (json.JSONDecodeError, OSError):
        return []

def save_material_index(materials):
    ensure_material_storage()

    MATERIALS_INDEX.write_text(
        json.dumps(materials, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )

def validate_document(file_path):
    path = Path(file_path)

    if not path.exists() or not path.is_file():
        return False, "File not found."

    if path.suffix.lower() not in SUPPORTED_FORMATS:
        return False, "Unsupported file format."

    if path.stat().st_size == 0:
        return False, "The file is empty."

    if path.stat().st_size > 20 * 1024 * 1024:
        return False, "File is larger than 20 MB."

    return True, "Document accepted."

def extract_document_text(file_path):
    path = Path(file_path)
    extension = path.suffix.lower()

    valid, message = validate_document(path)

    if not valid:
        raise ValueError(message)

    if extension == ".txt":
        return path.read_text(encoding="utf-8-sig")

    if extension == ".docx":
        from docx import Document

        document = Document(str(path))

        paragraphs = [
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        ]

        table_text = []

        for table in document.tables:
            for row in table.rows:
                table_text.append(
                    " | ".join(cell.text for cell in row.cells)
                )

        return "\n".join(paragraphs + table_text)

    if extension == ".pdf":
        from pypdf import PdfReader

        reader = PdfReader(str(path))

        pages = [
            page.extract_text() or ""
            for page in reader.pages
        ]

        return "\n".join(pages)

    raise ValueError("Unsupported document format.")

def clean_document_text(text):
    text = text.replace("\x00", "")
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()

def split_document_into_chunks(text, max_words=500):
    words = text.split()

    chunks = []

    for start in range(0, len(words), max_words):
        chunk = " ".join(
            words[start:start + max_words]
        )

        if chunk.strip():
            chunks.append(chunk)

    return chunks

def import_learning_material(file_path):
    path = Path(file_path)

    valid, message = validate_document(path)

    if not valid:
        raise ValueError(message)

    raw_text = extract_document_text(path)
    cleaned_text = clean_document_text(raw_text)

    if not cleaned_text:
        raise ValueError(
            "No readable text was found. "
            "Scanned PDFs may need OCR first."
        )

    file_hash = hashlib.sha256(
        path.read_bytes()
    ).hexdigest()

    materials = load_material_index()

    existing = next(
        (
            item for item in materials
            if item["file_hash"] == file_hash
        ),
        None
    )

    if existing:
        return existing

    material_id = f"DOC-{file_hash[:12]}"

    text_path = MATERIALS_DIR / f"{material_id}.txt"

    text_path.write_text(
        cleaned_text,
        encoding="utf-8"
    )

    material = {
        "id": material_id,
        "title": path.stem,
        "original_filename": path.name,
        "format": path.suffix.lower(),
        "file_hash": file_hash,
        "text_file": text_path.name,
        "word_count": len(cleaned_text.split()),
        "imported_at": datetime.now().isoformat(),
        "status": "IMPORTED"
    }

    materials.append(material)
    save_material_index(materials)

    return material

def get_material_text(material_id):
    materials = load_material_index()

    material = next(
        (
            item for item in materials
            if item["id"] == material_id
        ),
        None
    )

    if material is None:
        raise ValueError("Learning material not found.")

    text_path = MATERIALS_DIR / material["text_file"]

    if not text_path.exists():
        raise FileNotFoundError(
            "The extracted material file is missing."
        )

    return text_path.read_text(encoding="utf-8")

def get_all_materials():
    return load_material_index()

def generate_question_drafts(material_id, limit=10):
    text = get_material_text(material_id)

    sentences = re.split(
        r"(?<=[.!?])\s+",
        text
    )

    drafts = []

    for sentence in sentences:
        sentence = sentence.strip()

        words = sentence.split()

        if len(words) < 8 or len(words) > 45:
            continue

        key_terms = re.findall(
            r"\b[A-Z][a-zA-Z]{3,}\b",
            sentence
        )

        if not key_terms:
            continue

        answer = key_terms[0]

        question = re.sub(
            rf"\b{re.escape(answer)}\b",
            "________",
            sentence,
            count=1
        )

        drafts.append({
            "question": question,
            "answer": answer,
            "source_sentence": sentence,
            "question_type": "fill_in_the_blank",
            "review_required": True
        })

        if len(drafts) >= limit:
            break

    return drafts

def save_lesson_drafts(material_id, drafts):
    draft_dir = MATERIALS_DIR / "drafts"
    draft_dir.mkdir(parents=True, exist_ok=True)

    draft_path = draft_dir / f"{material_id}_drafts.json"

    payload = {
        "material_id": material_id,
        "created_at": datetime.now().isoformat(),
        "status": "NEEDS_REVIEW",
        "questions": drafts
    }

    draft_path.write_text(
        json.dumps(payload, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )

    return draft_path

def load_lesson_drafts(material_id):
    draft_path = (
        MATERIALS_DIR
        / "drafts"
        / f"{material_id}_drafts.json"
    )

    if not draft_path.exists():
        return []

    payload = json.loads(
        draft_path.read_text(encoding="utf-8")
    )

    return payload.get("questions", [])

def process_learning_document(file_path, question_limit=10):
    material = import_learning_material(file_path)

    drafts = generate_question_drafts(
        material["id"],
        limit=question_limit
    )

    draft_path = save_lesson_drafts(
        material["id"],
        drafts
    )

    return {
        "material": material,
        "question_count": len(drafts),
        "draft_path": str(draft_path),
        "status": "NEEDS_REVIEW"
    }
   