#!/usr/bin/env python3
"""
Script de test pour le MCP Server docx-filler
"""

import asyncio
import sys
sys.path.insert(0, 'src')

from mcp_docx_filler import extract_company_data, find_fillable_fields, fill_document


async def test_extract():
    """Test extraction de données"""
    print("=" * 50)
    print("TEST: extract_company_data")
    print("=" * 50)

    result = await extract_company_data("tests/DC2-Acheteur1-rempli.docx")
    print(f"Success: {result.get('success')}")
    print(f"Data extracted:")
    for key, value in result.get('data', {}).items():
        print(f"  - {key}: {value}")
    print()
    return result


async def test_find_fields():
    """Test recherche de champs"""
    print("=" * 50)
    print("TEST: find_fillable_fields")
    print("=" * 50)

    result = await find_fillable_fields("tests/DC2-Acheteur2-vide.docx")
    print(f"Success: {result.get('success')}")
    print(f"Fields found: {result.get('total')}")
    for key, info in result.get('fields', {}).items():
        print(f"  - {key}: index {info['fill_index']} (label: {info['label'][:40]}...)")
    print()
    return result


async def test_fill():
    """Test remplissage complet"""
    print("=" * 50)
    print("TEST: fill_document")
    print("=" * 50)

    result = await fill_document(
        source_document="tests/DC2-Acheteur1-rempli.docx",
        template_document="tests/DC2-Acheteur2-vide.docx",
        output_path="tests/DC2-Acheteur2-rempli.docx"
    )

    print(f"Success: {result.get('success')}")
    print(f"Fields filled: {result.get('fields_filled')}")
    print(f"Output: {result.get('output_path')}")
    print("\nDetails:")
    for detail in result.get('details', []):
        status = detail['status']
        field = detail['field']
        if status == 'filled':
            print(f"  [OK] {field}: {detail['value']}")
        else:
            print(f"  [--] {field}: no data found")
    print()
    return result


async def main():
    print("\n" + "=" * 50)
    print("MCP DOCX-FILLER TEST SUITE")
    print("=" * 50 + "\n")

    # Créer les documents de test d'abord
    print("Creating test documents...")
    import create_test_docs
    create_test_docs.create_source_document()
    create_test_docs.create_template_document()
    print()

    # Tests
    await test_extract()
    await test_find_fields()
    await test_fill()

    print("=" * 50)
    print("ALL TESTS COMPLETED")
    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(main())
