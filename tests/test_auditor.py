from finagent.agent import InvoiceData
from finagent.auditor import FinancialAuditor


def _build_sample_invoice(**overrides) -> InvoiceData:
    base = {
        "invoice_id": "INV-2026-999",
        "date": "2026-12-01",
        "supplier": "Test Corp SAS",
        "description": "Prestation de conseil IT",
        "amount_ht": 1000.00,
        "vat_rate": 20.0,
        "vat_amount": 200.00,
        "amount_ttc": 1200.00,
        "currency": "EUR",
    }
    base.update(overrides)
    return InvoiceData(**base)


def test_valid_invoice_passes_audit() -> None:
    auditor = FinancialAuditor(use_ai_advisor=False)
    invoice = _build_sample_invoice()

    result = auditor.audit_invoice(invoice, source_file="valid.pdf")

    assert result.is_valid is True
    assert result.anomalies == []


def test_detects_vat_calculation_mismatch() -> None:
    auditor = FinancialAuditor(use_ai_advisor=False)
    # 20% de 1000 EUR = 200 EUR attendus, mais 100 EUR factures
    invoice = _build_sample_invoice(vat_amount=100.00, amount_ttc=1100.00)

    result = auditor.audit_invoice(invoice, source_file="bad_vat.pdf")

    assert result.is_valid is False
    assert any("Incoherence TVA" in anomaly for anomaly in result.anomalies)


def test_detects_ttc_total_mismatch() -> None:
    auditor = FinancialAuditor(use_ai_advisor=False)
    # 1000 + 200 = 1200 EUR attendus, mais 1350 EUR affiches
    invoice = _build_sample_invoice(amount_ttc=1350.00)

    result = auditor.audit_invoice(invoice, source_file="bad_ttc.pdf")

    assert result.is_valid is False
    assert any("Erreur de total TTC" in anomaly for anomaly in result.anomalies)


def test_batch_audit_detects_duplicate_invoices() -> None:
    auditor = FinancialAuditor(use_ai_advisor=False)
    inv_original = _build_sample_invoice(invoice_id="INV-DUP-01", supplier="Acme IT")
    inv_duplicate = _build_sample_invoice(invoice_id="inv-dup-01", supplier="acme it ")

    results = auditor.audit_batch(
        [("facture_1.pdf", inv_original), ("facture_1_copie.pdf", inv_duplicate)]
    )

    assert results[0].is_valid is True
    assert results[1].is_valid is False
    assert any("Doublon detecte" in anomaly for anomaly in results[1].anomalies)