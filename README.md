# 🤖 Nota Bot - Documentation Complète

**Version:** 3.0 (Refactored)  
**Dernière mise à jour:** Avril 2026  
**Statut:** ✅ Production Ready

---

## 📋 Table des Matières

1. [Installation & Setup](#installation--setup)
2. [Systèmes Principaux](#systèmes-principaux)
3. [Commandes Disponibles](#commandes-disponibles)
4. [Configuration](#configuration)
5. [Dépannage](#dépannage)

---

## 🚀 Installation & Setup

### Prérequis
- Python 3.10+
- discord.py >= 2.4.0
- Fichier `.env` avec `DISCORD_TOKEN`

### Installation

```bash
# 1. Installer les dépendances
pip install -r requirements.txt

# 2. Configurer le token
cp .env.example .env
# Éditer .env et ajouter votre token

# 3. Lancer le bot
python main.py
```

### Structure du Projet

```
Nota Bot/
├── bot/
│   ├── cogs/              # Extensions (modèles)
│   │   ├── logs.py        # Système de logs V2
│   │   ├── tickets.py     # Tickets style DraftBot
│   │   ├── moderation.py  # Modération complète
│   │   ├── leveling.py    # XP & Leveling
│   │   ├── utilities.py   # Utilitaires (info, avatar, etc.)
│   │   └── ...            # 20+ autres cogs
│   ├── core.py            # Client principal
│   ├── database.py        # SQLite database
│   ├── embeds.py          # Système d'embeds uniformes
│   ├── i18n.py            # Traductions FR/EN (150+ clés)
│   └── ...
├── data/
│   └── notabot.db         # Base de données SQLite
├── main.py                # Entry point
├── requirements.txt       # Dépendances
└── README.md              # Cette doc
```

---

## 🎯 Systèmes Principaux

### 1. 📊 Système de Logs (Refait V2)

**Features:**
- Embeds ultra-propres avec couleurs différentes par type
- Couverture complète : messages, éditions, membres, rôles, vocal, bans, kicks
- Gestion des cas spéciaux (contenu vide, truncation)
- Logs console détaillés

**Événements loggés:**
- ✅ Message supprimé
- ✅ Message édité
- ✅ Membre arrivé
- ✅ Membre parti
- ✅ Modification de rôles
- ✅ Changement de surnom
- ✅ Ban/Unban
- ✅ Changements vocaux

**Configuration:**
```
/setlog [log_type] [channel]   → Configurer un canal
/viewlogs                      → Voir la configuration
```

**Types de logs:**
- `log_msg` - Messages (suppressions, éditions)
- `log_mem` - Membres (arrivée, départ, nick, rôles)
- `log_mod` - Modération (ban, kick)
- `log_rol` - Rôles (modifications)
- `log_voc` - Vocal (connexion, départ, changement)
- `log_sal` - Salons
- `log_inv` - Invitations
- `log_imp` - Important

---

### 2. 🎫 Système de Tickets (Style DraftBot)

**Features:**
- Panneau avec bouton "Créer un Ticket"
- Modal pour raison du ticket
- Permissions système correctes
- Boutons : Fermer, Ajouter, Retirer, Claim, Renommer
- Confirmation avant fermeture
- Transcripts complets
- Database intégrée

**Commandes:**
```
/ticketsetup [category] [support_role] [panel_channel]
    → Configurer le système

/ticketpanel [channel]
    → Envoyer le panneau dans un salon

/tickettranscript
    → Télécharger le transcript (dans le salon du ticket)
```

**Boutons disponibles dans le ticket:**
- 🔒 Fermer (avec confirmation)
- ➕ Ajouter un membre
- ➖ Retirer un membre
- 🤝 Claim (staff prend en charge)
- ✏️ Renommer

**Permissions:**
- Créateur : Fermer, Renommer
- Staff : Tous les boutons
- Public : Aucun accès (sauf créateur & staff)

---

### 3. 🌍 Système de Traduction (i18n V2)

**Couverture:** 150+ clés de traduction  
**Langues:** Français (Fr) & Anglais (En)  
**Fallback:** EN → Clé elle-même

**Utilisation dans le code:**
```python
from bot.i18n import t

message = t(lang, "mod.ban.ok", user="Dupont", reason=" (spam)")
# Français: "**Dupont** a été banni (spam)."
# Anglais: "Banned **Dupont** (spam)."
```

**Catégories de traductions:**
- `generic.*` - Messages génériques
- `mod.*` - Modération
- `ticket.*` - Tickets
- `logs.*` - Logs
- `economy.*` - Économie
- `level.*` - Leveling
- `roles.*` - Rôles
- `channels.*` - Salons
- `util.*` - Utilitaires
- Et plus...

---

### 4. 🎨 Système d'Embeds Uniforme

**Couleurs disponibles:**
- `SUCCESS` (0x57F287) - Vert
- `ERROR` (0xED4245) - Rouge
- `INFO` (0x5865F2) - Bleu
- `WARNING` (0xFEE75C) - Jaune
- `LEVEL` (0xEB459E) - Rose
- `MOD` (0xED4245) - Rouge
- `GOLD` (0xF0B232) - Or
- `CYAN` (0x00D4FF) - Cyan
- `ACCENT` (0x5865F2) - Blurple
- `MIDNIGHT` (0x2B2D31) - Noir

**Fonctions d'embeds:**
```python
ok_embed(title, description, guild=None, fields=None)      # ✅ Succès
err_embed(title, description, guild=None, fields=None)     # ❌ Erreur
info_embed(title, description, guild=None, fields=None)    # ℹ️ Info
warn_embed(title, description, guild=None, fields=None)    # ⚠️ Attention
```

**Tous les embeds incluent:**
- Icône appropriée (✅, ❌, ℹ️, ⚠️, etc.)
- Couleur thématique
- Footer avec nom du serveur
- Icône du serveur (si disponible)

---

## 📌 Commandes Disponibles

### 🛡️ Modération

```
/ban [member] [reason]          → Bannir un membre
/unban [user_id]                → Débannir un utilisateur
/kick [member] [reason]         → Expulser un membre
/timeout [member] [minutes]     → Mettre en timeout (mute)
/untimeout [member]             → Retirer le timeout
/mute [member] [minutes]        → Alias pour timeout

/warn [member] [reason]         → Avertir un membre
/warns [member]                 → Voir les avertissements
/clearwarns [member]            → Effacer les avertissements d'un membre

/blacklist [member]             → Ajouter à la liste noire
/unblacklist [user]             → Retirer de la liste noire
/blacklistlist                  → Voir la liste noire

/clear [amount]                 → Supprimer X messages
/clearroom [batches]            → Effacer tout le salon
```

### 🎫 Tickets

```
[Bouton] Créer un ticket       → Ouvrir un modal
/ticketsetup [...]             → Configurer les tickets
/ticketpanel [channel]         → Envoyer le panneau
/tickettranscript              → Télécharger transcript
```

### 📊 Leveling

```
/rank [user]                    → Voir le rang d'un utilisateur
/leaderboard [page]            → Classement XP global
/vrank [user]                  → Statistiques vocales
/vleaderboard                  → Classement temps vocal
```

### 💰 Économie

```
/economy balance [user]        → Voir le solde
/economy daily                 → Récompense quotidienne
/economy profile [user]        → Profil économique complet
```

### 📋 Utilitaires

```
/help                          → Menu d'aide complet
/ping                          → Latence du bot
/uptime                        → Temps d'activité
/avatar [user]                 → Avatar d'un utilisateur
/banner [user]                 → Bannière utilisateur/serveur
/userinfo [user]               → Infos sur un utilisateur
/serverinfo                    → Infos sur le serveur
/roleinfo [role]               → Infos sur un rôle
```

### 📊 Logs

```
/setlog [log_type] [channel]   → Configurer un canal de log
/viewlogs                      → Voir la configuration
```

---

## ⚙️ Configuration

### Par Serveur

Chaque serveur peut configurer:
- **Langue** (FR/EN)
- **Canaux de logs** (messages, modération, rôles, etc.)
- **Système de tickets** (catégorie, rôles staff)
- **Leveling** (activé/désactivé, boost de rôles)
- **Économie** (prix, récompenses)

### Commandes de Config

```
/language set [fr/en]         → Définir la langue du serveur

/setlog [type] [channel]       → Table de log
/ticketsetup [...]            → Configurer les tickets
```

---

## 🐛 Dépannage

### Le bot ne démarre pas
1. Vérifier le token dans `.env`
2. Vérifier les permissions du bot
3. Regarder les logs console pour les erreurs

### Les commandes ne fonctionnent pas
1. Vérifier que les `Permissions` sont correctes
2. Vérifier que le bot a les rôles nécessaires
3. S'assurer que `/` est utilisé (slash commands)

### Les logs ne s'affichent pas
1. Configurer les canaux avec `/setlog`
2. Vérifier que le bot peut envoyer des messages
3. Vérifier les permissions des canaux

### Les tickets ne se créent pas
1. Lancer `/ticketsetup` avec les paramètres corrects
2. Vérifier que la catégorie existe
3. Vérifier que le bot a les permissions

---

## 🔄 Mises à Jour Récentes (V3.0)

### ✅ Implémenté
- ✅ Système de logs V2 (embeds ultra-propres)
- ✅ Système de tickets type DraftBot
- ✅ Système de traduction complet (150+ clés)
- ✅ Commandes utilitaires améliorées
- ✅ Database optimisé
- ✅ Gestion d'erreurs robuste
- ✅ Embeds uniformes partout

### 🔜 Possibilités Futures
- Auto-modération (liens, insultes)
- Système de suggestions
- Rôles automatiques amélioré
- Statistiques serveur détaillées
- Système d'invitations

---

## 📞 Support

Pour toute question ou bug:
1. Vérifier la doc above
2. Regarder les logs du bot
3. Vérifier les permissions Discord

---

## 📜 Licence

MIT License - Liberté d'utilisation commerciale et personnelle

---

**Nota Bot** • Un bot Discord professionnel et complet  
*Développé avec ❤️ en Python + discord.py*
