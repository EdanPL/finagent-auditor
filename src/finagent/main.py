import argparse
from datetime import datetime
from pathlib import Path
import pandas as pd

from finagent.agent import InvoiceExtractionAgent
from finagent.auditor import AuditResult, FinancialAuditor
from finagent.extractor import extract_text_from_pdf


def export_reports(results: list[AuditResult], output_dir: Path) -> tuple[Path, Path]:
    """Exporte les resultats d'audit aux formats CSV et Excel."""
    output_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    rows = []
    for res in results:
        inv = res.invoice_data
        rows.append(
            {
                "Fichier Source": res.source_file,
                "Statut": "CONFORME" if res.is_valid else "ANOMALIE",
                "Numero Facture": inv.invoice_id,
                "Date": inv.date,
                "Fournisseur": inv.supplier,
                "Description": inv.description,
                "Montant HT": inv.amount_ht,
                "Taux TVA (%)": inv.vat_rate,
                "Montant TVA": inv.vat_amount,
                "Montant TTC": inv.amount_ttc,
                "Devise": inv.currency,
                "Anomalies Detectees": " | ".join(res.anomalies) if res.anomalies else "Aucune",
                "Note d'Audit": res.audit_note,
            }
        )

    df = pd.DataFrame(rows)

    csv_path = output_dir / f"audit_report_{timestamp}.csv"
    xlsx_path = output_dir / f"audit_report_{timestamp}.xlsx"

    df.to_csv(csv_path, index=False, sep=";", encoding="utf-8-sig")
    df.to_excel(xlsx_path, index=False, sheet_name="Rapport_Audit")

    return csv_path, xlsx_path


def run_pipeline(input_dir: Path, output_dir: Path) -> None:
    """Execute le pipeline complet : Extraction -> Structuration IA -> Audit -> Export."""
    pdf_files = sorted(input_dir.glob("*.pdf"))
    if not pdf_files:
        print(f"[INFO] Aucun fichier PDF trouve dans {input_dir}")
        return

    print(f"=== FinAgent-Auditor : Analyse de {len(pdf_files)} facture(s) ===\n")

    extractor_agent = InvoiceExtractionAgent()
    auditor = FinancialAuditor(use_ai_advisor=True)

    extracted_batch = []
    for pdf_path in pdf_files:
        print(f"[1/2] Extraction IA : {pdf_path.name}...")
        raw_text = extract_text_from_pdf(pdf_path)
        invoice_data = extractor_agent.extract_invoice_data(raw_text)
        extracted_batch.append((pdf_path.name, invoice_data))

    print("\n[2/2] Execution des controles comptables et generation des notes d'audit...\n")
    audit_results = auditor.audit_batch(extracted_batch)

    valid_count = sum(1 for r in audit_results if r.is_valid)
    anomaly_count = len(audit_results) - valid_count

    for res in audit_results:
        status_label = "CONFORME" if res.is_valid else "ALERTE  "
        print(f"[{status_label}] {res.source_file} ({res.invoice_data.invoice_id}) : {res.audit_note}")

    csv_path, xlsx_path = export_reports(audit_results, output_dir)

    print("\n=== Synthese de l'audit ===")
    print(f"Total traite : {len(audit_results)} | Conformes : {valid_count} | En anomalie : {anomaly_count}")
    print(f"Rapport Excel genere : {xlsx_path}")
    print(f"Rapport CSV genere   : {csv_path}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Pipeline d'audit financier automatise par Agentic AI."
    )
    parser.add_argument(
        "--input-dir",
        type=Path,
        default=Path("data/input_pdfs"),
        help="Dossier contenant les factures PDF a auditer",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data/output"),
        help="Dossier de sortie des rapports d'audit",
    )
    args = parser.parse_args()
    run_pipeline(input_dir=args.input_dir, output_dir=args.output_dir)


if __name__ == "__main__":
    main()