import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field
from finagent.agent import InvoiceData

load_dotenv()


class AuditResult(BaseModel):
    """Resultat complet de l'audit d'une facture."""

    source_file: str
    invoice_data: InvoiceData
    is_valid: bool
    anomalies: list[str] = Field(default_factory=list)
    audit_note: str


ADVISOR_SYSTEM_INSTRUCTION = """
Tu es un auditeur financier senior au sein de la direction comptable d'une grande banque.
A partir des donnees d'une facture et de la liste technique des anomalies detectees, redige une note d'audit concise (2 a 3 phrases maximum) en francais.
Indique clairement le probleme constate et la decision operationnelle recommandee (ex: mise en suspens du reglement, demande de facture rectificative / avoir au fournisseur, rejet pour doublon).
Reste factuel, formel et sans fioritures.
"""


class FinancialAuditor:
    """Moteur d'audit hybride : controles deterministes + synthese de conformite par IA."""

    TOLERANCE: float = 0.02

    def __init__(
        self,
        use_ai_advisor: bool = True,
        model_name: str = "gemini-3.5-flash-lite",
    ) -> None:
        self.use_ai_advisor = use_ai_advisor
        self.model_name = model_name
        self.client: genai.Client | None = None

        if self.use_ai_advisor:
            if not os.getenv("GEMINI_API_KEY"):
                raise EnvironmentError(
                    "La variable GEMINI_API_KEY est requise lorsque use_ai_advisor=True."
                )
            self.client = genai.Client()

    def _generate_compliance_note(
        self, invoice: InvoiceData, anomalies: list[str]
    ) -> str:
        """Genere une recommandation d'audit via Gemini pour les factures en anomalie."""
        if not self.client:
            return "Anomalie(s) detectee(s) : " + " | ".join(anomalies)

        prompt = (
            f"Facture : {invoice.invoice_id} | Fournisseur : {invoice.supplier} | "
            f"Date : {invoice.date}\n"
            f"Montants extraits : HT={invoice.amount_ht:.2f} {invoice.currency}, "
            f"TVA ({invoice.vat_rate}%)={invoice.vat_amount:.2f} {invoice.currency}, "
            f"TTC={invoice.amount_ttc:.2f} {invoice.currency}\n"
            f"Anomalies techniques relevees :\n- " + "\n- ".join(anomalies)
        )

        response = self.client.models.generate_content(
            model=self.model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=ADVISOR_SYSTEM_INSTRUCTION,
                temperature=0.1,
            ),
        )
        return (response.text or "").strip()

    def audit_invoice(
        self,
        invoice: InvoiceData,
        source_file: str,
        seen_invoices: set[tuple[str, str]] | None = None,
    ) -> AuditResult:
        """Execute les controles comptables sur une facture extraite."""
        anomalies: list[str] = []

        # 1. Controle des montants positifs
        if invoice.amount_ht <= 0 or invoice.amount_ttc <= 0:
            anomalies.append(
                f"Montant invalide ou nul (HT={invoice.amount_ht:.2f}, TTC={invoice.amount_ttc:.2f})."
            )

        # 2. Verification du calcul de la TVA (HT * taux / 100)
        expected_vat = round(invoice.amount_ht * (invoice.vat_rate / 100.0), 2)
        if abs(invoice.vat_amount - expected_vat) > self.TOLERANCE:
            anomalies.append(
                f"Incoherence TVA : {invoice.vat_amount:.2f} {invoice.currency} facture "
                f"contre {expected_vat:.2f} {invoice.currency} attendus (taux {invoice.vat_rate}%)."
            )

        # 3. Verification du total TTC (HT + TVA)
        expected_ttc = round(invoice.amount_ht + invoice.vat_amount, 2)
        if abs(invoice.amount_ttc - expected_ttc) > self.TOLERANCE:
            anomalies.append(
                f"Erreur de total TTC : {invoice.amount_ttc:.2f} {invoice.currency} affiche "
                f"contre {expected_ttc:.2f} {invoice.currency} attendus (HT + TVA)."
            )

        # 4. Detection de doublon (couple fournisseur + numero de facture)
        if seen_invoices is not None:
            invoice_key = (
                invoice.supplier.strip().lower(),
                invoice.invoice_id.strip().upper(),
            )
            if invoice_key in seen_invoices:
                anomalies.append(
                    f"Doublon detecte : la facture {invoice.invoice_id} du fournisseur "
                    f"'{invoice.supplier}' a deja ete traitee dans ce lot."
                )
            else:
                seen_invoices.add(invoice_key)

        if not anomalies:
            return AuditResult(
                source_file=source_file,
                invoice_data=invoice,
                is_valid=True,
                anomalies=[],
                audit_note="RAS - Facture conforme aux controles comptables.",
            )

        note = self._generate_compliance_note(invoice, anomalies)
        return AuditResult(
            source_file=source_file,
            invoice_data=invoice,
            is_valid=False,
            anomalies=anomalies,
            audit_note=note,
        )

    def audit_batch(
        self, extracted_items: list[tuple[str, InvoiceData]]
    ) -> list[AuditResult]:
        """Audite un lot complet de factures en conservant la memoire des doublons."""
        seen_invoices: set[tuple[str, str]] = set()
        results: list[AuditResult] = []

        for source_file, invoice_data in extracted_items:
            result = self.audit_invoice(
                invoice=invoice_data,
                source_file=source_file,
                seen_invoices=seen_invoices,
            )
            results.append(result)

        return results