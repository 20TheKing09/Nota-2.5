#!/bin/bash
# Nota Bot - Script de démarrage sécurisé (Linux/Mac)

echo ""
echo "╔══════════════════════════════════════════════╗"
echo "║        NOTA BOT - Démarrage Sécurisé         ║"
echo "║            Version 3.0 - Avril 2026          ║"
echo "╚══════════════════════════════════════════════╝"
echo ""

# Vérification du fichier .env
if [ ! -f ".env" ]; then
    echo "❌ ERREUR: Fichier .env non trouvé!"
    echo ""
    echo "📖 Consultez CONFIG_SETUP.md pour configurer le bot."
    echo ""
    exit 1
fi

# Vérification du token
TOKEN=$(grep "^DISCORD_TOKEN=" .env | cut -d'=' -f2 | xargs)
if [ -z "$TOKEN" ]; then
    echo "❌ ERREUR: DISCORD_TOKEN non configuré dans .env!"
    echo ""
    exit 1
fi

if [ "$TOKEN" = "your_bot_token_here" ]; then
    echo "❌ ERREUR: Vous devez remplacer le TOKEN par votre vrai token!"
    echo ""
    echo "📖 Guide: CONFIG_SETUP.md"
    echo ""
    exit 1
fi

echo "✅ Configuration trouvée"
echo "✅ Token valide"
echo ""
echo "🚀 Démarrage du bot..."
echo ""

# Lancement du bot
python3 main.py

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ Erreur au démarrage!"
    echo "Consultez les logs ci-dessus."
    exit 1
fi
