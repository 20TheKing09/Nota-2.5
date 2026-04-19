"""
Système de Traduction Complet - i18n V2
Support complet FR/EN, fallback automatique, cache en mémoire
"""

from __future__ import annotations

import logging
from typing import Any

log = logging.getLogger("notabot.i18n")


def _fmt(s: str, kwargs: dict[str, Any]) -> str:
    """Formater une string avec des paramètres."""
    try:
        return s.format(**kwargs)
    except Exception as e:
        log.warning(f"Format error in '{s}': {e}")
        return s


def t(lang: str | None, key: str, **kwargs: Any) -> str:
    """
    Récupérer une traduction.
    
    Paramètres:
        lang: Code de langue (fr, en, etc.)
        key: Clé de traduction (ex: "mod.ban.ok")
        **kwargs: Paramètres de formatage
    
    Retour:
        La chaîne traduite ou la clé si non trouvée
    """
    code = "fr" if (lang or "").lower().startswith("fr") else "en"
    bucket = STRINGS.get(code, STRINGS["en"])
    
    # Rechercher la clé
    s = bucket.get(key)
    
    # Fallback en anglais si clé non trouvée
    if not s and code != "en":
        s = STRINGS["en"].get(key)
    
    # Fallback final: retourner la clé elle-même
    if not s:
        s = key
    
    return _fmt(s, kwargs)


# ============ STRINGS COMPLÈTES ============

STRINGS: dict[str, dict[str, str]] = {
    "en": {
        # === GÉNÉRIQUES ===
        "generic.no_guild": "This command must be used in a server.",
        "generic.no_perm": "You don't have permission to use this.",
        "generic.error": "Something went wrong: {error}",
        "generic.done": "Done.",
        "generic.loading": "Loading...",
        "generic.success": "Success!",
        "generic.invalid_input": "Invalid input provided.",
        "generic.not_found": "Not found.",
        "generic.already_exists": "Already exists.",

        # === LANGAGE ===
        "language.set": "Server language set to **{lang}**.",
        "language.current": "Current language: **{lang}**.",
        "language.invalid": "Invalid language. Use `fr` or `en`.",

        # === MODÉRATION ===
        "mod.ban.ok": "Banned **{user}**{reason}.",
        "mod.ban.error": "Cannot ban this member.",
        "mod.unban.ok": "Unbanned user `{user_id}`.",
        "mod.unban.error": "User is not banned.",
        "mod.kick.ok": "Kicked **{user}**{reason}.",
        "mod.kick.error": "Cannot kick this member.",
        "mod.timeout.ok": "Timed out **{user}** for {minutes} minute(s).{reason}",
        "mod.timeout.error": "Cannot timeout this member.",
        "mod.untimeout.ok": "Removed timeout from **{user}**.",
        "mod.untimeout.error": "Cannot remove timeout.",
        "mod.mute.ok": "Muted **{user}** for {minutes} minute(s).{reason}",
        "mod.mute.error": "Cannot mute this member.",
        "mod.unmute.ok": "Unmuted **{user}**.",
        "mod.unmute.error": "Cannot unmute this member.",
        "mod.removewarn.ok": "Removed warning #{warn_id} from **{user}**.",
        "mod.removewarn.error": "Cannot remove warning.",
        "mod.warn.error": "Cannot warn this member.",
        "mod.warns.title": "Warnings for {user}",
        "mod.warns.empty": "No warnings.",
        "mod.warns.line": "`#{id}` by <@{mod}> — {reason}",
        "mod.clearwarns.ok": "Cleared {n} warning(s) for **{user}**.",
        "mod.clearwarns.error": "Cannot clear warnings.",
        "mod.blacklist.ok": "Blacklisted **{user}**.",
        "mod.blacklist.error": "Cannot blacklist this member.",
        "mod.unblacklist.ok": "Removed **{user}** from blacklist.",
        "mod.unblacklist.error": "User is not blacklisted.",
        "mod.blacklistlist.title": "Blacklisted Users",
        "mod.blacklistlist.empty": "Nobody is blacklisted.",
        "mod.clear.ok": "Deleted **{n}** message(s).",
        "mod.clear.error": "Cannot delete messages.",
        "mod.clearroom.ok": "Cleared the channel ({n} messages).",
        "mod.clearroom.error": "Cannot clear the channel.",

        # === CHANNELS & ROLES ===
        "channels.lock.ok": "Channel locked.",
        "channels.lock.error": "Cannot lock channel.",
        "channels.unlock.ok": "Channel unlocked.",
        "channels.unlock.error": "Cannot unlock channel.",
        "channels.slowmode.ok": "Slowmode set to **{seconds}** seconds.",
        "channels.slowmode.error": "Cannot set slowmode.",
        "channels.lockdown.ok": "Lockdown enabled.",
        "channels.lockdown.error": "Cannot enable lockdown.",
        "channels.unlockdown.ok": "Lockdown lifted.",
        "channels.vlock.ok": "Voice channel locked.",
        "channels.vlock.error": "Cannot lock voice.",
        "channels.vunlock.ok": "Voice channel unlocked.",
        "channels.vunlock.error": "Cannot unlock voice.",
        
        "roles.add.ok": "Added role {role} to **{user}**.",
        "roles.add.error": "Cannot add role.",
        "roles.remove.ok": "Removed role {role} from **{user}**.",
        "roles.remove.error": "Cannot remove role.",
        "roles.rolelock.ok": "Role changes locked for **{user}**.",
        "roles.roleunlock.ok": "Role changes unlocked for **{user}**.",

        # === LEVELING ===
        "level.rank.title": "{user}'s Rank",
        "level.rank.text": "**Level** {level} · **XP** {xp}/{need}\n**Voice** {vh}h {vm}m",
        "level.lb.title": "Message XP Leaderboard",
        "level.vrank.title": "Voice Statistics",
        "level.vlb.title": "Voice Time Leaderboard",
        "level.addxp.ok": "Added {n} XP to **{user}**.",
        "level.reset.ok": "Reset leveling for **{user}**.",

        # === LOGS ===
        "logs.set": "Log channel `{log_type}` set to {channel}.",
        "logs.set.error": "Cannot set log channel.",
        "logs.view.title": "Log Channels",
        "logs.view.empty": "No log channels configured.",
        
        # === TICKETS ===
        "ticket.setup.ok": "Tickets configured.",
        "ticket.setup.error": "Cannot setup tickets.",
        "ticket.create.ok": "Ticket created! {channel}",
        "ticket.create.error": "Cannot create ticket.",
        "ticket.already.open": "You already have an open ticket: {channel}",
        "ticket.close.ok": "Ticket closed.",
        "ticket.close.error": "Cannot close ticket.",
        "ticket.add.ok": "Member added to ticket.",
        "ticket.add.error": "Cannot add member.",
        "ticket.remove.ok": "Member removed from ticket.",
        "ticket.remove.error": "Cannot remove member.",
        "ticket.claim.ok": "Ticket claimed by {user}.",
        "ticket.claim.error": "Cannot claim ticket.",
        "ticket.rename.ok": "Ticket renamed.",
        "ticket.rename.error": "Cannot rename ticket.",
        "ticket.not.staff": "Only staff can use this.",
        "ticket.not.creator": "Only the creator can use this.",

        # === WELCOME ===
        "welcome.enabled": "Welcome messages enabled.",
        "welcome.disabled": "Welcome messages disabled.",
        "welcome.set.ok": "Welcome channel set.",
        "welcome.view": "Welcome: {on}\nGoodbye: {off}\nChannels: {ch}",

        # === ÉCONOMIE ===
        "economy.balance": "**{user}** has {coins} {currency}",
        "economy.not_enough": "Not enough {currency}.",
        "economy.transfer.ok": "Transferred {amount} {currency} to {user}.",
        "economy.transfer.error": "Cannot transfer {currency}.",
        "economy.daily.ok": "Daily reward: **+{amount}** {currency}",
        "economy.daily.cooldown": "Daily reward available in {time}.",

        # === UTILITAIRES ===
        "util.ping": "Latency: **{ms}** ms · Gateway: **{gw}**",
        "util.uptime": "Uptime: **{days}d {hours}h {minutes}m**",
        "util.avatar": "Avatar",
        "util.banner": "Banner",
        "util.userinfo.title": "User Information",
        "util.serverinfo.title": "Server Information",
        "util.roleinfo.title": "Role Information",

        # === OWNER ===
        "owner.sync.ok": "Synced **{n}** command(s).",
        "owner.whitelist.add": "Added to whitelist.",
        "owner.whitelist.remove": "Removed from whitelist.",

        # === CONFIGURATION ===
        "config.logs.ok": "Logs configured.",
        "config.tickets.ok": "Tickets configured.",
        "config.automod.ok": "Auto-moderation configured.",
        "config.moderation.ok": "Moderation configured.",

        # === FONCTIONNALITÉS ===
        "feature.disabled": "This feature is disabled.",
        "feature.not_available": "This feature is not available.",
        "permission.required": "Permission required: {perm}",
    },
    
    "fr": {
        # === GÉNÉRIQUES ===
        "generic.no_guild": "Cette commande doit être utilisée sur un serveur.",
        "generic.no_perm": "Vous n'avez pas la permission d'utiliser ceci.",
        "generic.error": "Une erreur s'est produite : {error}",
        "generic.done": "Terminé.",
        "generic.loading": "Chargement...",
        "generic.success": "Succès !",
        "generic.invalid_input": "Entrée invalide.",
        "generic.not_found": "Non trouvé.",
        "generic.already_exists": "Existe déjà.",

        # === LANGAGE ===
        "language.set": "Langue du serveur définie sur **{lang}**.",
        "language.current": "Langue actuelle : **{lang}**.",
        "language.invalid": "Langue invalide. Utilisez `fr` ou `en`.",

        # === MODÉRATION ===
        "mod.ban.ok": "**{user}** a été banni{reason}.",
        "mod.ban.error": "Impossible de bannir ce membre.",
        "mod.unban.ok": "L'utilisateur `{user_id}` a été débanni.",
        "mod.unban.error": "L'utilisateur n'est pas banni.",
        "mod.kick.ok": "**{user}** a été expulsé{reason}.",
        "mod.kick.error": "Impossible d'expulser ce membre.",
        "mod.timeout.ok": "**{user}** en timeout pendant {minutes} minute(s).{reason}",
        "mod.timeout.error": "Impossible de timeout ce membre.",
        "mod.untimeout.ok": "Timeout retiré pour **{user}**.",
        "mod.untimeout.error": "Impossible de retirer le timeout.",
        "mod.mute.ok": "**{user}** en silence pour {minutes} minute(s).{reason}",
        "mod.mute.error": "Impossible de mettre en silence.",
        "mod.warn.ok": "**{user}** averti (avertissement #{n}).{reason}",
        "mod.warn.error": "Impossible d'avertir ce membre.",
        "mod.warns.title": "Avertissements pour {user}",
        "mod.warns.empty": "Aucun avertissement.",
        "mod.warns.line": "`#{id}` par <@{mod}> — {reason}",
        "mod.clearwarns.ok": "Suppression de {n} avertissement(s) pour **{user}**.",
        "mod.clearwarns.error": "Impossible de supprimer les avertissements.",
        "mod.blacklist.ok": "**{user}** ajouté à la liste noire.",
        "mod.blacklist.error": "Impossible d'ajouter à la liste noire.",
        "mod.unblacklist.ok": "**{user}** retiré de la liste noire.",
        "mod.unblacklist.error": "L'utilisateur n'est pas sur la liste noire.",
        "mod.blacklistlist.title": "Utilisateurs sur liste noire",
        "mod.blacklistlist.empty": "Personne n'est sur la liste noire.",
        "mod.clear.ok": "**{n}** message(s) supprimé(s).",
        "mod.clear.error": "Impossible de supprimer les messages.",
        "mod.clearroom.ok": "Salon vidé ({n} messages).",
        "mod.clearroom.error": "Impossible de vider le salon.",

        # === CHANNELS & ROLES ===
        "channels.lock.ok": "Salon verrouillé.",
        "channels.lock.error": "Impossible de verrouiller le salon.",
        "channels.unlock.ok": "Salon déverrouillé.",
        "channels.unlock.error": "Impossible de déverrouiller.",
        "channels.slowmode.ok": "Ralenti défini à **{seconds}** secondes.",
        "channels.slowmode.error": "Impossible de définir le ralenti.",
        "channels.lockdown.ok": "Confinement activé.",
        "channels.lockdown.error": "Impossible d'activer le confinement.",
        "channels.unlockdown.ok": "Confinement levé.",
        "channels.vlock.ok": "Salon vocal verrouillé.",
        "channels.vlock.error": "Impossible de verrouiller le vocal.",
        "channels.vunlock.ok": "Salon vocal déverrouillé.",
        "channels.vunlock.error": "Impossible de déverrouiller le vocal.",
        
        "roles.add.ok": "Rôle {role} ajouté à **{user}**.",
        "roles.add.error": "Impossible d'ajouter le rôle.",
        "roles.remove.ok": "Rôle {role} retiré de **{user}**.",
        "roles.remove.error": "Impossible de retirer le rôle.",
        "roles.rolelock.ok": "Changements de rôles verrouillés pour **{user}**.",
        "roles.roleunlock.ok": "Changements de rôles déverrouillés pour **{user}**.",

        # === LEVELING ===
        "level.rank.title": "Rang de {user}",
        "level.rank.text": "**Niveau** {level} · **XP** {xp}/{need}\n**Vocal** {vh}h {vm}m",
        "level.lb.title": "Classement XP des messages",
        "level.vrank.title": "Statistiques vocales",
        "level.vlb.title": "Classement temps vocal",
        "level.addxp.ok": "**{n}** XP ajouté à **{user}**.",
        "level.reset.ok": "Leveling réinitialisé pour **{user}**.",

        # === LOGS ===
        "logs.set": "Canal de logs `{log_type}` défini sur {channel}.",
        "logs.set.error": "Impossible de définir le canal de logs.",
        "logs.view.title": "Canaux de logs",
        "logs.view.empty": "Aucun canal de logs configuré.",
        
        # === TICKETS ===
        "ticket.setup.ok": "Tickets configurés.",
        "ticket.setup.error": "Impossible de configurer les tickets.",
        "ticket.create.ok": "Ticket créé ! {channel}",
        "ticket.create.error": "Impossible de créer le ticket.",
        "ticket.already.open": "Vous avez déjà un ticket ouvert : {channel}",
        "ticket.close.ok": "Ticket fermé.",
        "ticket.close.error": "Impossible de fermer le ticket.",
        "ticket.add.ok": "Membre ajouté au ticket.",
        "ticket.add.error": "Impossible d'ajouter un membre.",
        "ticket.remove.ok": "Membre retiré du ticket.",
        "ticket.remove.error": "Impossible de retirer un membre.",
        "ticket.claim.ok": "Ticket pris en charge par {user}.",
        "ticket.claim.error": "Impossible de prendre en charge.",
        "ticket.rename.ok": "Ticket renommé.",
        "ticket.rename.error": "Impossible de renommer.",
        "ticket.not.staff": "Seul le staff peut utiliser ceci.",
        "ticket.not.creator": "Seul le créateur peut utiliser ceci.",

        # === WELCOME ===
        "welcome.enabled": "Messages de bienvenue activés.",
        "welcome.disabled": "Messages de bienvenue désactivés.",
        "welcome.set.ok": "Canal de bienvenue défini.",
        "welcome.view": "Bienvenue : {on}\nAu revoir : {off}\nSalons : {ch}",

        # === ÉCONOMIE ===
        "economy.balance": "**{user}** a {coins} {currency}",
        "economy.not_enough": "Pas assez de {currency}.",
        "economy.transfer.ok": "Transféré {amount} {currency} à {user}.",
        "economy.transfer.error": "Impossible de transférer les {currency}.",
        "economy.daily.ok": "Récompense quotidienne : **+{amount}** {currency}",
        "economy.daily.cooldown": "Récompense disponible dans {time}.",

        # === UTILITAIRES ===
        "util.ping": "Latence : **{ms}** ms · Passerelle : **{gw}**",
        "util.uptime": "Temps d'activité : **{days}j {hours}h {minutes}m**",
        "util.avatar": "Avatar",
        "util.banner": "Bannière",
        "util.userinfo.title": "Informations utilisateur",
        "util.serverinfo.title": "Informations serveur",
        "util.roleinfo.title": "Informations sur le rôle",

        # === OWNER ===
        "owner.sync.ok": "**{n}** commande(s) synchronisée(s).",
        "owner.whitelist.add": "Ajouté à la liste blanche.",
        "owner.whitelist.remove": "Retiré de la liste blanche.",

        # === CONFIGURATION ===
        "config.logs.ok": "Logs configurés.",
        "config.tickets.ok": "Tickets configurés.",
        "config.automod.ok": "Auto-modération configurée.",
        "config.moderation.ok": "Modération configurée.",

        # === FONCTIONNALITÉS ===
        "feature.disabled": "Cette fonctionnalité est désactivée.",
        "feature.not_available": "Cette fonctionnalité n'est pas disponible.",
        "permission.required": "Permission requise : {perm}",

        # === MODÉRATION ===
        "mod.mute.ok": "**{user}** mute (timeout) pendant {minutes} minute(s).{reason}",
        "mod.warn.ok": "**{user}** a reçu un avertissement (warn #{n}).{reason}",
        "mod.warns.title": "Avertissements pour {user}",
        "mod.warns.empty": "Aucun avertissement.",
        "mod.warns.line": "`#{id}` par <@{mod}> — {reason}",
        "mod.clearwarns.ok": "{n} avertissement(s) effacé(s) pour **{user}**.",
        "mod.blacklist.ok": "**{user}** a été ajouté à la blacklist.",
        "mod.unblacklist.ok": "**{user}** a été retiré de la blacklist.",
        "mod.blacklistlist.title": "Utilisateurs blacklistés",
        "mod.blacklistlist.empty": "Personne n'est blacklisté.",
        "mod.clear.ok": "**{n}** message(s) supprimé(s).",
        "mod.clearroom.ok": "Salon vidé ({n} messages supprimés).",

        # === CHANNELS ===
        "channels.lock.ok": "Salon verrouillé.",
        "channels.unlock.ok": "Salon déverrouillé.",
        "channels.slowmode.ok": "Slowmode réglé sur **{seconds}** secondes.",
        "channels.lockdown.ok": "Lockdown activé pour les salons textuels.",
        "channels.unlockdown.ok": "Lockdown levé.",
        "channels.hideall.ok": "Salons masqués (sauf le salon exempté).",
        "channels.unhideall.ok": "Visibilité des salons restaurée.",
        "channels.vlock.ok": "Salon vocal verrouillé.",
        "channels.vunlock.ok": "Salon vocal déverrouillé.",

        # === ROLES ===
        "roles.roleadd.ok": "Rôle {role} ajouté à **{user}**.",
        "roles.roleremove.ok": "Rôle {role} retiré à **{user}**.",
        "roles.rolelock.ok": "Changements de rôles verrouillés pour **{user}**.",
        "roles.roleunlock.ok": "Changements de rôles déverrouillés pour **{user}**.",
        "roles.temprole.ok": "Rôle temporaire {role} donné à **{user}** jusqu'à <t:{ts}:F>.",
        "roles.removetemp.ok": "Rôle temporaire retiré pour **{user}**.",
        "roles.rankup.ok": "**{user}** promu avec {role}.",
        "roles.derank.ok": "**{user}** rétrogradé (rôle {role} retiré).",
        "level.rank.title": "Rang de {user}",
        "level.rank.text": "**Niveau** {level} · **XP** {xp}/{need}\n**Vocal** {vh}h {vm}m",
        "level.lb.title": "Classement XP (messages)",
        "level.vrank.title": "Statistiques vocales",
        "level.vlb.title": "Classement temps vocal",
        "level.admin.addxp": "{n} XP ajouté(s) à **{user}**.",
        "level.admin.reset": "Données de niveau réinitialisées pour **{user}**.",
        "welcome.view": "Bienvenue : {on}\nDépart : {off}\nSalons : {ch}",
        "logs.set": "Salon de logs `{log_type}` défini sur {channel}.",
        "logs.view.title": "Salons de logs",
        "masterlog.set": "Serveur hub des logs maîtres défini.",
        "masterlog.toggle": "Logs centralisés : **{state}**.",
        "security.raid": "Mode raid : **{state}**.",
        "confession.sent": "Votre confession a été envoyée anonymement.",
        "confession.disabled": "Les confessions sont désactivées sur ce serveur.",
        "util.avatar": "Avatar",
        "util.random": "Tirage aléatoire : {a}, {b}",
        "util.test": "Latence : **{ms}** ms · Passerelle : **{gw}**",
        "owner.sync": "**{n}** commande(s) synchronisée(s).",
        "owner.whitelist.add": "Ajouté à la whitelist.",
        "owner.whitelist.remove": "Retiré de la whitelist.",
        "backup.created": "Sauvegarde enregistrée sous `{name}` ({scope}).",
        "backup.list.title": "Sauvegardes",
        "backup.rename.ok": "Sauvegarde renommée.",
        "mod.mute.ok": "**{user}** rendu muet pour {minutes} minute(s).{reason}",
        "mod.mute.error": "Impossible de rendre ce membre muet.",
        "mod.unmute.ok": "**{user}** peut à nouveau parler.",
        "mod.unmute.error": "Impossible de retirer le statut muet.",
        "mod.removewarn.ok": "Avertissement #{warn_id} retiré pour **{user}**.",
        "mod.removewarn.error": "Impossible de retirer l'avertissement.",

        # === HELP MENU ===
        "help.page.title": "🚀 NOTA BOT - Votre Compagnon Serveur Ultime",
        "help.page.description": "**Le Bot Discord Tout-en-Un - Encore Meilleur ! 🔥**",
        "help.moderation.title": "🛡️ MODÉRATION - Sécurisez Votre Serveur",
        "help.roles.title": "🎖️ RÔLES & SALONS - Contrôle Avancé",
        "help.leveling.title": "📊 SYSTÈME DE NIVEAUX - Suivi de la Croissance",
        "help.economy.title": "💰 ÉCONOMIE - Gagnez & Dépensez",
        "help.gambling.title": "🎲 JEUX DE HASARD - 30+ Jeux Amusants !",
        "help.fun.title": "🎮 JEUX & DIVERTISSEMENT",
        "help.tickets.title": "🎫 TICKETS & SONDAGES - Outils Communautaires",
        "help.info.title": "📋 INFORMATIONS & SERVEUR",
        "help.advanced.title": "🤖 FONCTIONNALITÉS AVANCÉES - IA & Plus",
        "help.security.title": "🔐 SÉCURITÉ & ASTUCES",
        "help.support.title": "💜 SUPPORT & RETOURS",

        # === ÉCONOMIE COMPLÈTE ===
        "economy.daily.ok": "Récompense quotidienne : **+{amount}** pièces !",
        "economy.daily.already": "Reviens demain ! Prochaine fois : {time}",
        "economy.work.ok": "Travail complété : **+{amount}** pièces",
        "economy.beg.ok": "Quelqu'un t'a donné **{amount}** pièces",
        "economy.fish.ok": "Tu as attrapé du poisson : **+{amount}** pièces",
        "economy.mine.ok": "Tu as miné : **+{amount}** pièces ⛏️",
        "economy.hunt.ok": "Chasse réussie : **+{amount}** pièces 🏹",
        "economy.farm.ok": "Récolte : **+{amount}** pièces 🌾",
        "economy.crime.ok": "Braquage réussi ! **+{amount}** pièces",
        "economy.crime.fail": "Pris par la police ! Amende : **-{amount}** pièces",
        "economy.rob.ok": "Vol réussi ! **+{amount}** pièces volées à {user}",
        "economy.rob.fail": "Pris ! Amende : **-{amount}** pièces",
        "economy.pay.ok": "**{amount}** pièces envoyées à {user}",
        "economy.coinflip.heads": "Pile ! **×2** tes pièces",
        "economy.coinflip.tails": "Face ! Tu perds",
        "economy.dice.win": "Dé: {roll} - **×{mult}**",
        "economy.slots.jackpot": "JACKPOT! Les 3 correspondent!",
        "economy.slots.two": "2 correspondent - Gain : **×2**",
        "economy.roulette.red": "🔴 Rouge - **×2** les pièces",
        "economy.roulette.black": "⚫ Noir - **×2** les pièces",
        "economy.roulette.green": "🟢 Vert - **×15** les pièces !",
        "economy.shop.buy": "Acheté **{item}** pour **{amount}** pièces",
        "economy.shop.sold": "Vendu **{item}** pour **{amount}** pièces",
        "economy.bank.deposit": "Déposé **{amount}** pièces au banque",
        "economy.bank.withdraw": "Retiré **{amount}** pièces du banque",
        
        # === JEUX ===
        "game.trivia.correct": "✅ Correct ! +75 XP",
        "game.trivia.wrong": "❌ Mauvaise réponse. C'était : {answer}",
        "game.coinflip.heads": "Pile !",
        "game.coinflip.tails": "Face !",
        "game.rps.win": "🎉 Tu gagnes !",
        "game.rps.lose": "💀 Tu perds !",
        "game.rps.draw": "🤝 Égalité !",
        
        # === TICKETS ===
        "ticket.created": "🎫 Ticket créé : {channel}",
        "ticket.closed": "Ticket fermé par {user}",
        "ticket.added": "**{user}** ajouté au ticket",
        "ticket.removed": "**{user}** retiré du ticket",
        "ticket.claimed": "Ticket pris en charge par {user}",
        
        # === SONDAGES & VOTES ===
        "poll.created": "📊 Sondage créé avec {count} options",
        "poll.voted": "Ton vote a été enregistré!",
        
        # === GIVEAWAYS ===
        "giveaway.started": "🎁 Giveaway lancé! Prime: **{prize}**",
        "giveaway.ended": "🎁 Giveaway terminé! Gagnant: {winner}",
        "giveaway.reroll": "Reroll effectué - Nouveau gagnant: {winner}",
        
        # === DIVERTISSEMENT ===
        "fun.8ball": "🔮 Réponse de la Boule de Cristal",
        "fun.joke": "😄 Voici une blague",
        "fun.wyr": "Ça ou ça ? 🤔",
        "fun.reverse": "🔄 Texte inversé",
        "fun.flip": "🙃 Texte flipé",
        
        # === AIDE & SUPPORT ===
        "help.commands": "📜 Commandes Disponibles",
        "help.page": "Page {current}/{total}",
        "support.need_help": "❓ Besoin d'aide ?",
        "support.report_bug": "🐛 Signaler un bug",
        "support.suggest": "💡 Suggérer une fonctionnalité",
    },
}


async def guild_lang(db: Any, guild_id: int | None) -> str:
    if not guild_id:
        return "en"
    return await db.get_guild_language(guild_id)
