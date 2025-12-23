FROM python:3.11-slim

WORKDIR /app

# Installer les dépendances système minimales
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copier d'abord les requirements pour optimiser le cache
COPY requirements.txt .

# Installer les dépendances Python
RUN pip install --no-cache-dir -r requirements.txt

# Copier le code source depuis src/
COPY src/ /app/

# Créer un répertoire pour les documents (si nécessaire)
RUN mkdir -p /app/documents

# Port par défaut pour FastMCP SSE (8000)
EXPOSE 8000

# Variables d'environnement pour FastMCP
ENV FASTMCP_HOST=0.0.0.0
ENV FASTMCP_PORT=8000

# Lancer le serveur FastMCP en mode SSE
CMD ["python", "/app/mcp_docx_filler.py"]