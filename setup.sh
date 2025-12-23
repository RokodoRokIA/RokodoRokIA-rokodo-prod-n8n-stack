#!/bin/bash
# Script d'installation pour docx-filler MCP Server

set -e

echo "=== Installation de docx-filler MCP Server ==="

# Créer un environnement virtuel
python3 -m venv venv
source venv/bin/activate

# Installer les dépendances
pip install --upgrade pip
pip install -r requirements.txt

echo ""
echo "=== Installation terminée ==="
echo ""
echo "Pour Claude Desktop, ajoutez ceci à votre configuration :"
echo "~/.config/claude/claude_desktop_config.json (Linux)"
echo "~/Library/Application Support/Claude/claude_desktop_config.json (macOS)"
echo ""
cat claude_desktop_config.json
echo ""
echo ""
echo "Pour tester manuellement :"
echo "source venv/bin/activate && python src/mcp_docx_filler.py"
