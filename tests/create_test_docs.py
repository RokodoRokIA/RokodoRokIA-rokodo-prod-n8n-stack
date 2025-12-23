#!/usr/bin/env python3
"""
Script pour créer les documents de test
"""

from docx import Document

def create_source_document():
    """Crée le document source pré-rempli (Acheteur 1)"""
    doc = Document()

    doc.add_heading("DC2 - Déclaration du Candidat", 0)
    doc.add_paragraph("Marché public - Acheteur 1")
    doc.add_paragraph("")

    doc.add_heading("Identification du candidat", level=1)
    doc.add_paragraph("")

    # Nom commercial
    doc.add_paragraph("Nom commercial :")
    doc.add_paragraph("ROKODO.IO")

    doc.add_paragraph("")

    # Adresse
    doc.add_paragraph("Adresse du siège social :")
    doc.add_paragraph("123 Avenue de l'Innovation")

    doc.add_paragraph("")

    # Code postal
    doc.add_paragraph("Code postal :")
    doc.add_paragraph("75001")

    doc.add_paragraph("")

    # Ville
    doc.add_paragraph("Ville :")
    doc.add_paragraph("Paris")

    doc.add_paragraph("")

    # Email
    doc.add_paragraph("Adresse électronique :")
    doc.add_paragraph("contact@rokodo.io")

    doc.add_paragraph("")

    # Téléphone
    doc.add_paragraph("Téléphone :")
    doc.add_paragraph("01 23 45 67 89")

    doc.add_paragraph("")

    # SIRET
    doc.add_paragraph("SIRET :")
    doc.add_paragraph("89198692900018")

    doc.add_paragraph("")

    # Forme juridique
    doc.add_paragraph("Forme juridique :")
    doc.add_paragraph("SAS")

    doc.add_paragraph("")

    # Capital
    doc.add_paragraph("Capital social :")
    doc.add_paragraph("10 000 EUR")

    doc.save("tests/DC2-Acheteur1-rempli.docx")
    print("Created: tests/DC2-Acheteur1-rempli.docx")


def create_template_document():
    """Crée le document template vide (Acheteur 2)"""
    doc = Document()

    doc.add_heading("DC2 - Déclaration du Candidat", 0)
    doc.add_paragraph("Marché public - Acheteur 2")
    doc.add_paragraph("(Structure légèrement différente)")
    doc.add_paragraph("")

    doc.add_heading("Renseignements sur le candidat", level=1)
    doc.add_paragraph("")

    # Les mêmes champs mais avec formulation légèrement différente
    # et des paragraphes vides à remplir

    doc.add_paragraph("Dénomination sociale / Nom commercial :")
    doc.add_paragraph("")  # À remplir

    doc.add_paragraph("")

    doc.add_paragraph("Adresse postale du siège :")
    doc.add_paragraph("")  # À remplir

    doc.add_paragraph("")

    doc.add_paragraph("Code postal :")
    doc.add_paragraph("")  # À remplir

    doc.add_paragraph("")

    doc.add_paragraph("Commune / Ville :")
    doc.add_paragraph("")  # À remplir

    doc.add_paragraph("")

    doc.add_paragraph("Courriel / Email :")
    doc.add_paragraph("")  # À remplir

    doc.add_paragraph("")

    doc.add_paragraph("Tél :")
    doc.add_paragraph("")  # À remplir

    doc.add_paragraph("")

    doc.add_paragraph("N° SIRET :")
    doc.add_paragraph("")  # À remplir

    doc.add_paragraph("")

    doc.add_paragraph("Statut juridique / Forme juridique :")
    doc.add_paragraph("")  # À remplir

    doc.add_paragraph("")

    doc.add_paragraph("Capital social :")
    doc.add_paragraph("")  # À remplir

    doc.save("tests/DC2-Acheteur2-vide.docx")
    print("Created: tests/DC2-Acheteur2-vide.docx")


if __name__ == "__main__":
    create_source_document()
    create_template_document()
    print("\nTest documents created successfully!")
    print("\nYou can now test with:")
    print("  python src/mcp_docx_filler.py")
