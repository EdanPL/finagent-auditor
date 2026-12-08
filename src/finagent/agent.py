import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

load_dotenv()


class InvoiceData(BaseModel):
    """Schema strict des donnees financieres extraites d'une facture."""

    invoice_id: str = Field(
        description="Identifiant ou numero unique de la facture (ex: INV-2026-101)"
    )
    date: str = Field(
        description="Date d'emission de la facture au format YYYY-MM-DD"
    )
    supplier: str = Field(
        description="Nom de l'entreprise ou du fournisseur emetteur"
    )
    description: str = Field(
        description="Intitule ou description principale de la prestation"
    )
    amount_ht: float = Field(
        description="Montant total Hors Taxes (HT)"
    )
    vat_rate: float = Field(
        description="Taux de TVA affiche en pourcentage (ex: 20.0 pour 20%)"
    )
    vat_amount: float = Field(
        description="Montant de la TVA en valeur absolue"
    )
    amount_ttc: float = Field(
        description="Montant total Toutes Taxes Comprises (TTC / Net a payer)"
    )
    currency: str = Field(
        default="EUR",
        description="Code devise ISO a 3 lettres (ex: EUR, USD)",
    )


SYSTEM_INSTRUCTION = """
Tu es un agent d'extraction comptable de haute precision travaillant pour la direction financiere d'une banque.
Extrais exactement les montants tels qu'ils sont inscrits sur la facture fournie.
REGLE CRITIQUE : Ne corrige JAMAIS une erreur de calcul ou un taux de TVA incoherent present dans le document.
Si le document affiche une TVA de 500.00 EUR sur 5000.00 EUR HT avec un taux affiche de 20%, extrais exactement ces valeurs brutes : un module d'audit aval se chargera de detecter l'anomalie.
"""


class InvoiceExtractionAgent:
    """Agent IA charge de convertir le texte brut d'une facture en objet Pydantic valide."""

    def __init__(self, model_name: str = "gemini-3.5-flash-lite") -> None:
        if not os.getenv("GEMINI_API_KEY"):
            raise EnvironmentError(
                "La variable GEMINI_API_KEY est manquante dans le fichier .env"
            )
        self.client = genai.Client()
        self.model_name = model_name

    def extract_invoice_data(self, raw_text: str) -> InvoiceData:
        """Appelle Gemini avec Structured Outputs pour obtenir une instance InvoiceData."""
        response = self.client.models.generate_content(
            model=self.model_name,
            contents=f"Extrais les donnees financieres de la facture suivante :\n\n{raw_text}",
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                response_mime_type="application/json",
                response_schema=InvoiceData,
                temperature=0.0,
            ),
        )

        if not isinstance(response.parsed, InvoiceData):
            raise RuntimeError(
                "L'agent IA n'a pas retourne une structure InvoiceData valide."
            )

        return response.parsed