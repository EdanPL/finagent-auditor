from pathlib import Path
import pdfplumber


def extract_text_from_pdf(pdf_path: str | Path) -> str:
    """Extrait le texte brut d'un fichier PDF page par page."""
    path = Path(pdf_path)
    if not path.exists():
        raise FileNotFoundError(f"Le fichier PDF est introuvable : {path}")

    extracted_pages: list[str] = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                extracted_pages.append(text.strip())

    full_text = "\n\n".join(extracted_pages)
    if not full_text:
        raise ValueError(f"Aucun texte extractible trouve dans le PDF : {path.name}")

    return full_text