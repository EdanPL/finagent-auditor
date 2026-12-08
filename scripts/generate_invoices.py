import os
from fpdf import FPDF

OUTPUT_DIR = "data/input_pdfs"

INVOICES = [
    {
        "filename": "FAC-2026-001.pdf",
        "invoice_id": "INV-2026-101",
        "date": "2026-11-04",
        "supplier": "CloudScale France SAS",
        "description": "Hebergement Cloud Souverain - Cluster Kubernetes",
        "amount_ht": 4500.00,
        "vat_rate": 20.0,
        "vat_amount": 900.00,
        "amount_ttc": 5400.00,
    },
    {
        "filename": "FAC-2026-002.pdf",
        "invoice_id": "INV-2026-102",
        "date": "2026-11-08",
        "supplier": "CyberShield Conseil",
        "description": "Audit de securite et Pentest API Bancaire",
        "amount_ht": 3200.00,
        "vat_rate": 20.0,
        "vat_amount": 640.00,
        "amount_ttc": 3840.00,
    },
    {
        # ANOMALIE 1 : Erreur sur le total TTC (2500 + 500 = 3000, affiche 3200)
        "filename": "FAC-2026-003.pdf",
        "invoice_id": "INV-2026-103",
        "date": "2026-11-12",
        "supplier": "DataFlow Analytics",
        "description": "Licence annuelle plateforme ETL Enterprise",
        "amount_ht": 2500.00,
        "vat_rate": 20.0,
        "vat_amount": 500.00,
        "amount_ttc": 3200.00,
    },
    {
        "filename": "FAC-2026-004.pdf",
        "invoice_id": "INV-2026-104",
        "date": "2026-11-15",
        "supplier": "DevOps Factory SARL",
        "description": "Mise en place pipelines CI/CD et conteneurisation",
        "amount_ht": 1850.00,
        "vat_rate": 20.0,
        "vat_amount": 370.00,
        "amount_ttc": 2220.00,
    },
    {
        "filename": "FAC-2026-005.pdf",
        "invoice_id": "INV-2026-105",
        "date": "2026-11-19",
        "supplier": "SecureNet Telecom",
        "description": "Liaison fibre dediee Datacenter Montreuil",
        "amount_ht": 890.00,
        "vat_rate": 20.0,
        "vat_amount": 178.00,
        "amount_ttc": 1068.00,
    },
    {
        # ANOMALIE 2 : Taux de TVA annonce a 20%, mais montant TVA calcule a 10% (500 EUR au lieu de 1000 EUR)
        "filename": "FAC-2026-006.pdf",
        "invoice_id": "INV-2026-106",
        "date": "2026-11-22",
        "supplier": "FinTech Advisory Partners",
        "description": "Accompagnement reglementaire et conformite DORA",
        "amount_ht": 5000.00,
        "vat_rate": 20.0,
        "vat_amount": 500.00,
        "amount_ttc": 5500.00,
    },
    {
        "filename": "FAC-2026-007.pdf",
        "invoice_id": "INV-2026-107",
        "date": "2026-11-26",
        "supplier": "GreenIT Solutions",
        "description": "Audit empreinte carbone et optimisation serveurs",
        "amount_ht": 1400.00,
        "vat_rate": 20.0,
        "vat_amount": 280.00,
        "amount_ttc": 1680.00,
    },
    {
        # ANOMALIE 3 : Doublon exact de la facture INV-2026-102 sous un autre nom de fichier
        "filename": "FAC-2026-008_relance.pdf",
        "invoice_id": "INV-2026-102",
        "date": "2026-11-08",
        "supplier": "CyberShield Conseil",
        "description": "Audit de securite et Pentest API Bancaire (Duplicata)",
        "amount_ht": 3200.00,
        "vat_rate": 20.0,
        "vat_amount": 640.00,
        "amount_ttc": 3840.00,
    },
]


def create_pdf(data: dict) -> None:
    pdf = FPDF()
    pdf.add_page()

    # En-tete fournisseur
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, data["supplier"], new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 8, f"Facture N° : {data['invoice_id']}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, f"Date d'emission : {data['date']}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, "Client : Direction IT - Groupe Bancaire", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(10)

    # Detail de la prestation
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Detail de la prestation :", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 8, f"- {data['description']}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(10)

    # Bloc financier
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 8, f"Montant Total HT : {data['amount_ht']:.2f} EUR", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, f"TVA ({data['vat_rate']:.1f}%) : {data['vat_amount']:.2f} EUR", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 10, f"Net a payer TTC : {data['amount_ttc']:.2f} EUR", new_x="LMARGIN", new_y="NEXT")

    filepath = os.path.join(OUTPUT_DIR, data["filename"])
    pdf.output(filepath)
    print(f"[OK] Genere : {filepath}")


if __name__ == "__main__":
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    for invoice in INVOICES:
        create_pdf(invoice)
    print("\nGeneration des 8 factures terminee.")