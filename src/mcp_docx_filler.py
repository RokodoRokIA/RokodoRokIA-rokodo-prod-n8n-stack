#!/usr/bin/env python3
"""
MCP Server DOCX Filler - Remplissage intelligent de documents DC/AE
Version compatible avec n8n MCP (SSE transport)
"""

from fastmcp import FastMCP
from docx import Document
import base64
import io
import os
import re

# Créer le serveur MCP
mcp = FastMCP("docx-filler")

# Labels spécifiques à rechercher
LABEL_PATTERNS = [
    ("siret", ["numéro siret", "n° siret", "siret"]),
    ("tva_intra", ["tva intracommunautaire", "identification européen"]),
    ("email", ["adresse électronique", "courriel", "e-mail"]),
    ("telephone", ["numéros de téléphone", "téléphone", "télécopie"]),
    ("adresse", ["adresses postale", "adresse postale", "siège social"]),
    ("nom_commercial", ["nom commercial", "dénomination sociale", "raison sociale"]),
    ("forme_juridique", ["forme juridique", "statut juridique"]),
    ("capital", ["capital social"]),
    ("pme", ["micro, une petite ou une moyenne entreprise"]),
    ("code_naf", ["code naf", "code ape"]),
]

CHECKBOX_UNCHECKED = ['☐', '□', '▢']
CHECKBOX_CHECKED = ['☒', '☑', '▣']


def load_doc(source: str) -> Document:
    """Charge un document DOCX depuis un chemin OU du base64."""
    if os.path.isfile(source):
        return Document(source)

    if source.startswith("UEsD"):
        content = base64.b64decode(source)
        return Document(io.BytesIO(content))

    if source.startswith("data:") and "base64," in source:
        b64_data = source.split("base64,")[1]
        content = base64.b64decode(b64_data)
        return Document(io.BytesIO(content))

    if len(source) > 1000 and "/" not in source[:100]:
        try:
            content = base64.b64decode(source)
            return Document(io.BytesIO(content))
        except:
            pass

    raise ValueError(f"Fichier non trouvé: {source[:100]}...")


def normalize(text: str) -> str:
    """Normalise le texte pour comparaison."""
    text = re.sub(r'^[■▪●○•\s▪]+', '', text)
    return text.lower().strip()


def has_checkbox(text: str) -> bool:
    """Vérifie si le texte contient une checkbox."""
    return any(c in text for c in CHECKBOX_UNCHECKED + CHECKBOX_CHECKED)


def is_checked(text: str) -> bool:
    """Vérifie si une checkbox est cochée."""
    return any(c in text for c in CHECKBOX_CHECKED)


def is_label(text: str) -> bool:
    """Vérifie si un paragraphe est un label."""
    return text.startswith('■') or text.startswith('[') or text.startswith('▪')


def is_value(text: str) -> bool:
    """Vérifie si un paragraphe est une valeur."""
    if not text:
        return False
    if is_label(text):
        return False
    if len(text) > 200:
        return False
    return True


def replace_checkbox_state(text: str, checked: bool) -> str:
    """Remplace l'état de la checkbox."""
    if checked:
        for c in CHECKBOX_UNCHECKED:
            text = text.replace(c, '☒')
    else:
        for c in CHECKBOX_CHECKED:
            text = text.replace(c, '☐')
    return text


def extract_all_fields(doc: Document) -> dict:
    """Extrait tous les champs du document."""
    paragraphs = doc.paragraphs
    extracted = {}
    used_indices = set()

    for field_name, patterns in LABEL_PATTERNS:
        if field_name in extracted:
            continue

        for i, p in enumerate(paragraphs):
            if i in used_indices:
                continue

            text_norm = normalize(p.text)
            matched = any(pattern.lower() in text_norm for pattern in patterns)

            if matched:
                for j in range(i + 1, min(i + 5, len(paragraphs))):
                    if j in used_indices:
                        continue

                    value_text = paragraphs[j].text.strip()
                    if is_value(value_text):
                        extracted[field_name] = {
                            "value": value_text,
                            "label_index": i,
                            "value_index": j
                        }
                        used_indices.add(j)
                        break
                    elif is_label(value_text):
                        break

                used_indices.add(i)
                break

    return extracted


def extract_checkboxes(doc: Document) -> list:
    """Extrait toutes les checkboxes."""
    paragraphs = doc.paragraphs
    checkboxes = []

    for i, p in enumerate(paragraphs):
        text = p.text.strip()
        if has_checkbox(text):
            signature = re.sub(r'[☐☒☑□▢▣]', '', text).strip().lower()[:60]
            checkboxes.append({
                "index": i,
                "text": text,
                "signature": signature,
                "checked": is_checked(text)
            })

    return checkboxes


def find_fillable_positions(doc: Document) -> dict:
    """Trouve les positions à remplir."""
    paragraphs = doc.paragraphs
    positions = {}
    used_indices = set()

    for field_name, patterns in LABEL_PATTERNS:
        if field_name in positions:
            continue

        for i, p in enumerate(paragraphs):
            if i in used_indices:
                continue

            text_norm = normalize(p.text)
            matched = any(pattern.lower() in text_norm for pattern in patterns)

            if matched:
                for j in range(i + 1, min(i + 5, len(paragraphs))):
                    if j in used_indices:
                        continue

                    value_text = paragraphs[j].text.strip()
                    if not value_text:
                        positions[field_name] = {
                            "label_index": i,
                            "fill_index": j,
                            "label_text": p.text[:50]
                        }
                        used_indices.add(j)
                        break
                    elif is_label(value_text):
                        break

                used_indices.add(i)
                break

    return positions


# ============================================================================
# Outils MCP
# ============================================================================

@mcp.tool()
def extract_company_data(source_document: str) -> str:
    """Extrait les données entreprise d'un document DC/AE pré-rempli.

    Args:
        source_document: Chemin vers le fichier DOCX source ou base64
    """
    try:
        doc = load_doc(source_document)
        data = extract_all_fields(doc)
        checkboxes = extract_checkboxes(doc)

        result = "=== Données texte extraites ===\n"
        for field, info in data.items():
            result += f"- {field}: {info['value']}\n"

        checked_boxes = [cb for cb in checkboxes if cb["checked"]]
        result += f"\n=== Checkboxes cochées ({len(checked_boxes)}) ===\n"
        for cb in checked_boxes[:10]:
            result += f"- [{cb['index']}] ☒ {cb['signature'][:40]}...\n"

        return result
    except Exception as e:
        return f"Erreur: {str(e)}"


@mcp.tool()
def find_fillable_fields(template_document: str) -> str:
    """Trouve les champs à remplir dans un document template.

    Args:
        template_document: Chemin vers le fichier DOCX template ou base64
    """
    try:
        doc = load_doc(template_document)
        positions = find_fillable_positions(doc)
        checkboxes = extract_checkboxes(doc)

        result = f"=== Champs texte à remplir ({len(positions)}) ===\n"
        for field, info in positions.items():
            result += f"- {field}: position {info['fill_index']}\n"

        result += f"\n=== Checkboxes ({len(checkboxes)}) ===\n"
        for cb in checkboxes[:10]:
            state = "☒" if cb["checked"] else "☐"
            result += f"- [{cb['index']}] {state}\n"

        return result
    except Exception as e:
        return f"Erreur: {str(e)}"


@mcp.tool()
def fill_document(source_document: str, template_document: str, output_path: str) -> str:
    """Remplit un document template avec les données d'un document source.

    Args:
        source_document: Document source pré-rempli (chemin ou base64)
        template_document: Document template vide (chemin ou base64)
        output_path: Chemin de sortie pour le document rempli
    """
    try:
        # Charger les documents
        source_doc = load_doc(source_document)
        template_doc = load_doc(template_document)

        # Extraire les données
        source_data = extract_all_fields(source_doc)
        source_checkboxes = extract_checkboxes(source_doc)

        # Trouver les positions
        template_positions = find_fillable_positions(template_doc)
        template_checkboxes = extract_checkboxes(template_doc)

        # Remplir les champs
        filled_text = []
        for field_name, pos_info in template_positions.items():
            if field_name in source_data:
                value = source_data[field_name]["value"]
                fill_index = pos_info["fill_index"]
                template_doc.paragraphs[fill_index].text = value
                filled_text.append(f"{field_name}: {value}")

        # Copier les checkboxes
        filled_checkboxes = 0
        for template_cb in template_checkboxes:
            for source_cb in source_checkboxes:
                if template_cb["signature"] == source_cb["signature"]:
                    if source_cb["checked"] != template_cb["checked"]:
                        new_text = replace_checkbox_state(
                            template_doc.paragraphs[template_cb["index"]].text,
                            source_cb["checked"]
                        )
                        template_doc.paragraphs[template_cb["index"]].text = new_text
                        filled_checkboxes += 1
                    break

        # Sauvegarder
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        template_doc.save(output_path)

        result = f"Document rempli avec succès!\n"
        result += f"Fichier: {output_path}\n\n"
        result += f"=== Champs texte remplis ({len(filled_text)}) ===\n"
        for f in filled_text:
            result += f"- {f}\n"
        result += f"\n=== Checkboxes modifiées: {filled_checkboxes} ===\n"

        return result
    except Exception as e:
        return f"Erreur: {str(e)}"


@mcp.tool()
def analyze_document(document_path: str) -> str:
    """Analyse la structure d'un document pour debug.

    Args:
        document_path: Chemin vers le fichier DOCX ou base64
    """
    try:
        doc = load_doc(document_path)

        result = f"=== Analyse ===\n"
        result += f"Paragraphes: {len(doc.paragraphs)}\n"
        result += f"Tableaux: {len(doc.tables)}\n\n"
        result += "Contenu:\n"

        for i, p in enumerate(doc.paragraphs):
            text = p.text.strip()
            if text:
                marker = " [CB]" if has_checkbox(text) else ""
                result += f"[{i}]: {text[:60]}...{marker}\n"

        return result
    except Exception as e:
        return f"Erreur: {str(e)}"


# ============================================================================
# Server Entry Point
# ============================================================================

if __name__ == "__main__":
    import sys

    # Afficher les infos de démarrage sur stderr
    print("Starting MCP DOCX Filler server...", file=sys.stderr)
    print("Tools available:", file=sys.stderr)
    print("  - extract_company_data", file=sys.stderr)
    print("  - find_fillable_fields", file=sys.stderr)
    print("  - fill_document", file=sys.stderr)
    print("  - analyze_document", file=sys.stderr)
    print("MCP endpoint: http://0.0.0.0:8000/mcp", file=sys.stderr)

    # Lancer en mode streamable-http pour n8n
    # bind to 0.0.0.0 for Docker networking
    import uvicorn
    mcp.run(transport="streamable-http", host="0.0.0.0", port=8000)
