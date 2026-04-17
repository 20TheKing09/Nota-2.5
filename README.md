# 🚀 NOTA BOT - Ultimate Discord Bot

**The Complete All-in-One Discord Solution**

![Version](https://img.shields.io/badge/Version-v4.0%20Ultra-blue)
![Status](https://img.shields.io/badge/Status-Production%20Ready-brightgreen)
![Python](https://img.shields.io/badge/Python-3.10%2B-yellow)

## ✨ What is NOTA BOT?

NOTA BOT is a **comprehensive Discord bot** with **150+ commands** covering:

- 💰 **Complete Economy System** (V4 - Ultra Secure with anti-exploit protection)
- 🛡️ **Advanced Moderation** (Ban, kick, warn, lockdown, role management)
- 📊 **Leveling System** (XP tracking, voice time, role rewards)
- 🎮 **30+ Games & Gambling** (Coinflip, dice, slots, roulette, trivia)
- 🎫 **Support Tickets** (Auto-channels, transcripts)
- 📊 **Polls & Voting** (Community decisions)
- 🤖 **AI Features** (Image generation, Q&A)
- 🌍 **Multi-Language** (English, French)

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Bot
```bash
cp .env.example .env
# Edit .env and add:
# DISCORD_TOKEN=your_token_here
# BOT_OWNER_IDS=your_discord_id
```

### 3. Run Bot
```bash
python main.py
```

Or use batch file:
```bash
START_BOT.bat  # Windows
bash start_bot.sh  # Linux/Mac
```

---

## 💡 Key Features

### 🛡️ Moderation & Security
```
/ban user reason       - Ban permanently
/kick user reason      - Remove from server
/timeout user mins     - Temporary mute
/warn user reason      - Add warning
/warns user           - View warnings
/clear amount         - Delete messages
/lockdown            - Emergency lock all channels
```

### 💰 Economy (REBALANCED & SECURE)
```
/economy daily       → 80-200 coins (24h)
/economy work        → 25-80 coins (1h)
/economy fish        → 30-100 coins (2h) 🎣
/economy mine        → 40-200 coins (3h) ⛏️
/economy hunt        → 25-120 coins (2h) 🏹
/economy farm        → 25-70 coins (1h) 🌾
/economy crime       → 100-250 coins if successful (3h) 25% success
/economy rob user    → Steal 2-10% max (8h) 50% success
/economy pay user amt → Send coins (max 50k, 2% tax)
```

**Security Features:**
- ✅ Anti-exploit protection
- ✅ Balance caps (5M max)
- ✅ Transaction limits
- ✅ Steal caps (2k max)
- ✅ Cooldown enforcement

### 🎮 Games & Gambling
```
/games coinflip amount    - 50/50 bet
/games dice amount        - 1-6x multiplier
/games slots amount       - 2-match (2x) 3-match (10x)
/games roulette color amt - Red/Black/Green
/game trivia             - Trivia question (+75 coins!)
/game blackjack          - vs Dealer
/game ttt               - Tic-tac-toe vs Bot
```

### 📊 Leveling
```
/rank [user]         - Your XP progress
/leaderboard [limit] - Top members
/vrank [user]        - Voice time stats
/levelrole level role - Set level reward
```

### 📋 Utility
```
/help              - Full command menu (13 pages!)
/serverinfo        - Server statistics
/userinfo [user]   - Member profile
/avatar [user]     - Profile picture
/ping              - Bot latency
/module list       - See active features
/module enable name - Turn on feature
```

---

## 📁 Project Structure

```
Nota Bot/
├── main.py                      # Entry point
├── requirements.txt             # Python dependencies
├── .env                         # Configuration (IGNORED)
├── .env.example                 # Template for .env
├── README.md                    # This file
├── START_BOT.bat               # Windows launcher
├── start_bot.sh                # Linux/Mac launcher
├── bot/
│   ├── core.py                 # Bot initialization & loading
│   ├── database.py             # SQLite database handler
│   ├── embeds.py               # Embed templates & styles
│   ├── checks.py               # Permission decorators
│   ├── i18n.py                 # Translations (EN/FR)
│   ├── modules_util.py         # Module toggle system
│   ├── ui_views.py             # Discord buttons & pagination
│   ├── cogs/
│   │   ├── economy_v4.py       # 💰 Economy (OVERHAULED)
│   │   ├── games.py            # 🎮 Mini-games
│   │   ├── fun_v2.py           # 🎨 Fun commands
│   │   ├── moderation.py       # 🛡️ Mod tools
│   │   ├── leveling_v2.py      # 📊 Leveling system
│   │   ├── tickets.py          # 🎫 Support tickets
│   │   ├── utilities.py        # Utility commands
│   │   ├── events.py           # Event listeners
│   │   ├── stats.py            # Statistics
│   │   └── ... (20+ more)
│   └── __init__.py
├── data/
│   └── (SQLite database files)
└── .git/
```

---

## 🔐 Security & Anti-Exploit

This bot includes **enterprise-level protections**:

| Protection | Details |
|-----------|---------|
| **Cooldowns** | Prevent spam & farming |
| **Balance Caps** | Max 5M coins |
| **Transfer Limits** | Max 50k per transaction |
| **Steal Limits** | Max 2k per robbery |
| **Tax System** | 2% on large transfers |
| **Confirmation** | Large transfers need approval |
| **Admin Limits** | Reduced give/remove/set |
| **Rate Limiting** | Appropriate cooldowns |
| **Data Validation** | All inputs checked |
| **Logging** | Transaction audit trail |

---

## 📊 Command Statistics

| Category | Count |
|----------|-------|
| Total Commands | 150+ |
| Games Available | 30+ |
| Modules | 25 |
| Languages | 2 (EN, FR) |
| Database Tables | 15+ |

---

## ⚙️ Configuration

### Environment Variables (.env)

```env
# REQUIRED
DISCORD_TOKEN=your_bot_token_here

# OPTIONAL (but recommended)
BOT_OWNER_IDS=123456789,987654321
DEV_GUILD_IDS=123456789

# DATABASE
DATABASE_URL=sqlite:///./data/bot.db
```

### Module Toggle

Enable/disable features per server:

```
/module list              # See all modules
/module enable economy    # Turn on economy
/module disable games     # Turn off games
```

---

## 🛠️ Troubleshooting

### Bot doesn't respond
1. Check `/ping` for latency
2. Verify `DISCORD_TOKEN` in `.env`
3. Ensure bot has proper permissions
4. Check command module is enabled: `/module list`

### Economy commands not working
1. Verify economy module is enabled
2. Check balance: `/economy balance`
3. Wait for cooldown to expire
4. Report to owner if persists

### Commands not showing up
1. Invite bot with `/` commands scope
2. Wait 1-5 minutes for slash commands to appear
3. Try `/` and wait for autocomplete
4. Restart Discord client

### Permission denied errors
1. Check channel permissions
2. Ensure bot has required permissions
3. Verify your role level
4. Check message/moderate members perms

---

## 📞 Getting Help

1. **Use `/help`** - 13 pages of documentation
2. **Check command descriptions** - Hover over commands
3. **Read embed fields** - Detailed info in responses
4. **Ask server staff** - They can help locally
5. **Report bugs** - Contact bot owner

---

## 🎓 Command Tips

### Economy Tips
- 💡 Use `/economy daily` to start
- 🎮 Gambling has cooldowns (2 minutes)
- 💰 Crime = risky (25% success)
- 🎯 Farm/hunt/fish have best cooldowns
- 🤝 Use `/economy pay` to trade

### Gaming Tips
- 🎲 Start with small bets
- 📊 Check odds before betting
- 🏆 Use `/game trivia` for free coins
- ⏱️ Remember cooldowns!
- 💎 Win big with smart strategy

### Moderation Tips
- ⚠️ Warn before banning
- 🔒 Use lockdown in emergencies
- 📝 Document reasons
- 🤝 Give appeals chance
- 📊 Check logs regularly

---

## 📝 Version History

| Version | Date | Notes |
|---------|------|-------|
| v4.0 Ultra | 2024 | Complete economy rebalance, security overhaul, new UI |
| v3.0 Remastered | 2024 | Major refactoring, core features |
| v2.0 | 2023 | Foundation |

---

## 🎯 Roadmap

### Coming Soon
- [ ] Stock/investment system
- [ ] More gambling variants
- [ ] Music player integration
- [ ] Web dashboard
- [ ] Item trading system

---

## 📜 License

MIT License - See LICENSE file for details

---

## 🙏 Credits

- Built with [discord.py](https://discordpy.readthedocs.io/)
- Python 3.10+
- ❤️ Lots of love and dedication

---

**⭐ If you find this bot useful, please star the repository!**

For support, questions, or suggestions, contact the server admins or bot owner.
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
