@echo off
REM Nota Bot - Script de démarrage sécurisé

echo.
echo ╔══════════════════════════════════════════════╗
echo ║        NOTA BOT - Démarrage Sécurisé         ║
echo ║            Version 3.0 - Avril 2026          ║
echo ╚══════════════════════════════════════════════╝
echo.

REM Vérification du fichier .env
if not exist ".env" (
    echo ❌ ERREUR: Fichier .env non trouvé!
    echo.
    echo 📖 Consultez CONFIG_SETUP.md pour configurer le bot.
    echo.
    pause
    exit /b 1
)

REM Vérification du token
for /f "tokens=2 delims==" %%i in ('findstr "DISCORD_TOKEN" .env') do set TOKEN=%%i
if "%TOKEN%"=="" (
    echo ❌ ERREUR: DISCORD_TOKEN non configuré dans .env!
    echo.
    timeout /t 3 >nul
    exit /b 1
)

if "%TOKEN%"=="your_bot_token_here" (
    echo ❌ ERREUR: Vous devez remplacer le TOKEN par votre vrai token!
    echo.
    echo 📖 Guide: CONFIG_SETUP.md
    echo.
    timeout /t 3 >nul
    exit /b 1
)

echo ✅ Configuration trouvée
echo ✅ Token valide
echo.
echo 🚀 Démarrage du bot...
echo.

REM Lancement du bot
python main.py

if errorlevel 1 (
    echo.
    echo ❌ Erreur au démarrage!
    echo Consultez les logs ci-dessus.
    pause
    exit /b 1
)
