"""
LOGS SYSTÈME V2 - Refonte complète
Logs détaillés, propres et fiables avec embeds ultra-stylisés
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import TYPE_CHECKING, Optional

import discord
from discord import app_commands
from discord.ext import commands

from bot.embeds import (
    ERROR, INFO, SUCCESS, WARNING, LEVEL, MOD, WELCOME, CYAN, GOLD, ICON
)
from bot.i18n import t

if TYPE_CHECKING:
    from bot.core import NotaBot

log = logging.getLogger("notabot.logs")

# Log types
LOG_TYPES = {
    "log_msg": "Messages",
    "log_mod": "Modération",
    "log_rol": "Rôles",
    "log_mem": "Membres",
    "log_sal": "Salon",
    "log_voc": "Vocal",
    "log_inv": "Invitations",
}


def _truncate(text: str, limit: int = 1024) -> str:
    """Tronquer le texte proprement avec ellipsis."""
    if len(text) <= limit:
        return text
    return text[:limit-3] + "..."


def _format_timestamp() -> str:
    """Timestamp formaté pour les logs."""
    return f"<t:{int(datetime.now(timezone.utc).timestamp())}:F>"


class LogsCog(commands.Cog):
    """Système de logs complet et détaillé."""
    
    def __init__(self, bot: NotaBot) -> None:
        self.bot = bot
        log.info("Logs cog initialized")

    async def _get_lang(self, guild: discord.Guild) -> str:
        """Récupérer la langue du serveur."""
        return await self.bot.db.get_guild_language(guild.id)

    async def _send_log(
        self,
        guild: discord.Guild,
        log_type: str,
        embed: discord.Embed,
    ) -> None:
        """Envoyer un log à tous les salons configurés."""
        log_channels = await self.bot.db.get_log_channels(guild.id)
        if not log_channels or log_type not in log_channels:
            return
        
        channel = guild.get_channel(int(log_channels[log_type]))
        if not channel or not isinstance(channel, discord.TextChannel):
            return
        
        try:
            await channel.send(embed=embed)
        except discord.HTTPException as e:
            log.error(f"Impossible d'envoyer le log: {e}")

    # ============ COMMANDES ============

    @app_commands.command(name="setlog", description="Configurer un canal de log")
    @app_commands.describe(
        log_type="Type de log",
        channel="Canal destination",
    )
    @app_commands.choices(
        log_type=[
            app_commands.Choice(name=name, value=key)
            for key, name in LOG_TYPES.items()
        ]
    )
    @app_commands.default_permissions(administrator=True)
    async def setlog_cmd(
        self,
        interaction: discord.Interaction,
        log_type: str,
        channel: discord.TextChannel,
    ) -> None:
        """Définir un canal pour un type de log."""
        assert interaction.guild
        
        try:
            await self.bot.db.set_log_channel(interaction.guild.id, log_type, channel.id)
            lang = await self._get_lang(interaction.guild)
            
            embed = discord.Embed(
                title=f"{ICON['success']} Canal de log configuré",
                description=f"**Type :** {LOG_TYPES.get(log_type, log_type)}\n**Canal :** {channel.mention}",
                color=SUCCESS,
            )
            embed.set_footer(text=f"Nota Bot • {interaction.guild.name}")
            
            await interaction.response.send_message(embed=embed, ephemeral=True)
            log.info(f"Log channel set: {log_type} → {channel.id} on guild {interaction.guild.id}")
        except Exception as e:
            log.error(f"Error setting log channel: {e}")
            embed = discord.Embed(
                title=f"{ICON['error']} Erreur",
                description=f"Impossible de configurer le canal : {str(e)}",
                color=ERROR,
            )
            embed.set_footer(text=f"Nota Bot • {interaction.guild.name}")
            await interaction.response.send_message(embed=embed, ephemeral=True)

    @app_commands.command(name="viewlogs", description="Voir les canaux de log configurés")
    @app_commands.default_permissions(administrator=True)
    async def viewlogs_cmd(self, interaction: discord.Interaction) -> None:
        """Afficher tous les canaux de log configurés."""
        assert interaction.guild
        
        try:
            log_channels = await self.bot.db.get_log_channels(interaction.guild.id)
            
            if not log_channels:
                embed = discord.Embed(
                    title=f"{ICON['info']} Canaux de log",
                    description="Aucun canal de log configuré. Utilisez `/setlog` pour en ajouter.",
                    color=INFO,
                )
            else:
                lines = []
                for log_type, channel_id in log_channels.items():
                    ch = interaction.guild.get_channel(int(channel_id))
                    if ch:
                        lines.append(f"• **{LOG_TYPES.get(log_type, log_type)}** → {ch.mention}")
                
                embed = discord.Embed(
                    title=f"{ICON['info']} Canaux de log",
                    description="\n".join(lines) if lines else "Aucun canal valide.",
                    color=INFO,
                )
            
            embed.set_footer(text=f"Nota Bot • {interaction.guild.name}")
            await interaction.response.send_message(embed=embed, ephemeral=True)
        except Exception as e:
            log.error(f"Error viewing logs: {e}")
            await interaction.response.send_message(
                f"Erreur : {str(e)}", ephemeral=True
            )

    # ============ ÉVÉNEMENTS ============

    @commands.Cog.listener()
    async def on_message_delete(self, message: discord.Message) -> None:
        """Log suppression de messages."""
        if not message.guild:
            return
        if message.author.bot:
            return
        
        try:
            embed = discord.Embed(
                title=f"{ICON['error']} Message supprimé",
                color=ERROR,
                timestamp=message.created_at,
            )
            
            # Auteur
            embed.add_field(
                name="👤 Auteur",
                value=f"{message.author.mention}\n`{message.author.id}`",
                inline=True,
            )
            
            # Salon
            embed.add_field(
                name="💬 Salon",
                value=f"{message.channel.mention}\n`{message.channel.id}`",
                inline=True,
            )
            
            # Contenu
            content = message.content or "*Aucun contenu*"
            if message.embeds:
                content = f"{content}\n\n[+{len(message.embeds)} embed(s)]"
            if message.attachments:
                content = f"{content}\n[+{len(message.attachments)} pièce(s) jointe(s)]"
            
            embed.add_field(
                name="📝 Contenu",
                value=_truncate(content),
                inline=False,
            )
            
            embed.set_footer(text=f"Nota Bot | ID du message: {message.id}")
            await self._send_log(message.guild, "log_msg", embed)
            
        except Exception as e:
            log.error(f"Error logging message delete: {e}")

    @commands.Cog.listener()
    async def on_message_edit(self, before: discord.Message, after: discord.Message) -> None:
        """Log modification de messages."""
        if not before.guild:
            return
        if before.author.bot:
            return
        # Ignorer les embeds générés automatiquement
        if before.content == after.content:
            return
        
        try:
            embed = discord.Embed(
                title=f"{ICON['info']} Message modifié",
                color=CYAN,
                timestamp=after.edit_at or after.created_at,
            )
            
            # Auteur
            embed.add_field(
                name="👤 Auteur",
                value=f"{before.author.mention}\n`{before.author.id}`",
                inline=True,
            )
            
            # Salon
            embed.add_field(
                name="💬 Salon",
                value=f"{before.channel.mention}\n`{before.channel.id}`",
                inline=True,
            )
            
            # Avant
            before_content = _truncate(before.content or "*Aucun contenu*", 512)
            embed.add_field(
                name="📌 Avant",
                value=before_content,
                inline=False,
            )
            
            # Après
            after_content = _truncate(after.content or "*Aucun contenu*", 512)
            embed.add_field(
                name="✏️ Après",
                value=after_content,
                inline=False,
            )
            
            embed.set_footer(text=f"Nota Bot | ID: {before.id}")
            await self._send_log(before.guild, "log_msg", embed)
            
        except Exception as e:
            log.error(f"Error logging message edit: {e}")

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member) -> None:
        """Log arrivée de membre."""
        if not member.guild:
            return
        
        try:
            embed = discord.Embed(
                title=f"{ICON['success']} Membre arrivé",
                color=SUCCESS,
                timestamp=datetime.now(timezone.utc),
            )
            
            embed.add_field(
                name="👤 Utilisateur",
                value=f"{member.mention}\n`{member.id}`",
                inline=True,
            )
            
            embed.add_field(
                name="📅 Compte créé",
                value=f"<t:{int(member.created_at.timestamp())}:F>",
                inline=True,
            )
            
            embed.set_thumbnail(url=member.display_avatar.url)
            embed.set_footer(text=f"Nota Bot • {member.guild.name}")
            
            await self._send_log(member.guild, "log_mem", embed)
            
        except Exception as e:
            log.error(f"Error logging member join: {e}")

    @commands.Cog.listener()
    async def on_member_remove(self, member: discord.Member) -> None:
        """Log départ de membre."""
        if not member.guild:
            return
        
        try:
            embed = discord.Embed(
                title=f"{ICON['error']} Membre parti",
                color=ERROR,
                timestamp=datetime.now(timezone.utc),
            )
            
            embed.add_field(
                name="👤 Utilisateur",
                value=f"{member.mention}\n`{member.id}`",
                inline=True,
            )
            
            embed.add_field(
                name="⏱️ Présent depuis",
                value=f"<t:{int(member.joined_at.timestamp())}:R>",
                inline=True,
            )
            
            if member.roles:
                role_list = ", ".join(f"<@&{r.id}>" for r in member.roles[1:])
                embed.add_field(
                    name="🎖️ Rôles",
                    value=role_list or "Aucun",
                    inline=False,
                )
            
            embed.set_thumbnail(url=member.display_avatar.url)
            embed.set_footer(text=f"Nota Bot • {member.guild.name}")
            
            await self._send_log(member.guild, "log_mem", embed)
            
        except Exception as e:
            log.error(f"Error logging member remove: {e}")

    @commands.Cog.listener()
    async def on_member_update(self, before: discord.Member, after: discord.Member) -> None:
        """Log modification de rôles/nick."""
        if not before.guild:
            return
        
        # Changement de rôles
        if before.roles != after.roles:
            try:
                before_roles = {r.id for r in before.roles}
                after_roles = {r.id for r in after.roles}
                
                added = after_roles - before_roles
                removed = before_roles - after_roles
                
                if not (added or removed):
                    return
                
                embed = discord.Embed(
                    title=f"{ICON['info']} Rôles modifiés",
                    color=GOLD,
                    timestamp=datetime.now(timezone.utc),
                )
                
                embed.add_field(
                    name="👤 Utilisateur",
                    value=f"{after.mention}\n`{after.id}`",
                    inline=True,
                )
                
                if added:
                    embed.add_field(
                        name="➕ Ajoutés",
                        value=", ".join(f"<@&{rid}>" for rid in added),
                        inline=False,
                    )
                
                if removed:
                    embed.add_field(
                        name="➖ Retirés",
                        value=", ".join(f"<@&{rid}>" for rid in removed),
                        inline=False,
                    )
                
                embed.set_footer(text=f"Nota Bot • {after.guild.name}")
                await self._send_log(after.guild, "log_rol", embed)
                
            except Exception as e:
                log.error(f"Error logging role update: {e}")
        
        # Changement de nick
        if before.nick != after.nick:
            try:
                embed = discord.Embed(
                    title=f"{ICON['info']} Surnom modifié",
                    color=CYAN,
                    timestamp=datetime.now(timezone.utc),
                )
                
                embed.add_field(
                    name="👤 Utilisateur",
                    value=f"{after.mention}\n`{after.id}`",
                    inline=True,
                )
                
                embed.add_field(
                    name="📝 Ancien",
                    value=before.nick or "Aucun",
                    inline=False,
                )
                
                embed.add_field(
                    name="✏️ Nouveau",
                    value=after.nick or "Aucun",
                    inline=False,
                )
                
                embed.set_footer(text=f"Nota Bot • {after.guild.name}")
                await self._send_log(after.guild, "log_mem", embed)
                
            except Exception as e:
                log.error(f"Error logging nick update: {e}")

    @commands.Cog.listener()
    async def on_member_ban(self, guild: discord.Guild, user: discord.User) -> None:
        """Log ban de membre."""
        if not guild:
            return
        
        try:
            embed = discord.Embed(
                title=f"{ICON['error']} Utilisateur banni",
                color=ERROR,
                timestamp=datetime.now(timezone.utc),
            )
            
            embed.add_field(
                name="👤 Utilisateur",
                value=f"{user.mention}\n`{user.id}`",
                inline=True,
            )
            
            embed.set_thumbnail(url=user.display_avatar.url)
            embed.set_footer(text=f"Nota Bot • {guild.name}")
            
            await self._send_log(guild, "log_mod", embed)
            
        except Exception as e:
            log.error(f"Error logging ban: {e}")

    @commands.Cog.listener()
    async def on_member_unban(self, guild: discord.Guild, user: discord.User) -> None:
        """Log unban de membre."""
        if not guild:
            return
        
        try:
            embed = discord.Embed(
                title=f"{ICON['success']} Utilisateur débanni",
                color=SUCCESS,
                timestamp=datetime.now(timezone.utc),
            )
            
            embed.add_field(
                name="👤 Utilisateur",
                value=f"{user.mention}\n`{user.id}`",
                inline=True,
            )
            
            embed.set_thumbnail(url=user.display_avatar.url)
            embed.set_footer(text=f"Nota Bot • {guild.name}")
            
            await self._send_log(guild, "log_mod", embed)
            
        except Exception as e:
            log.error(f"Error logging unban: {e}")

    @commands.Cog.listener()
    async def on_voice_state_update(
        self,
        member: discord.Member,
        before: discord.VoiceState,
        after: discord.VoiceState,
    ) -> None:
        """Log changements de vocal."""
        if not member.guild or member.bot:
            return
        
        if before.channel == after.channel:
            return
        
        try:
            if before.channel is None and after.channel is not None:
                # Arrivée en vocal
                embed = discord.Embed(
                    title=f"{ICON['success']} Connexion vocale",
                    color=SUCCESS,
                    timestamp=datetime.now(timezone.utc),
                )
                
                embed.add_field(
                    name="👤 Utilisateur",
                    value=f"{member.mention}\n`{member.id}`",
                    inline=True,
                )
                
                embed.add_field(
                    name="🎤 Salon vocal",
                    value=f"{after.channel.mention}",
                    inline=True,
                )
                
            elif before.channel is not None and after.channel is None:
                # Départ du vocal
                embed = discord.Embed(
                    title=f"{ICON['error']} Déconnexion vocale",
                    color=ERROR,
                    timestamp=datetime.now(timezone.utc),
                )
                
                embed.add_field(
                    name="👤 Utilisateur",
                    value=f"{member.mention}\n`{member.id}`",
                    inline=True,
                )
                
                embed.add_field(
                    name="🎤 Salon vocal",
                    value=f"{before.channel.mention}",
                    inline=True,
                )
                
            else:
                # Changement de salon vocal
                embed = discord.Embed(
                    title=f"{ICON['info']} Changement de salon vocal",
                    color=CYAN,
                    timestamp=datetime.now(timezone.utc),
                )
                
                embed.add_field(
                    name="👤 Utilisateur",
                    value=f"{member.mention}\n`{member.id}`",
                    inline=True,
                )
                
                embed.add_field(
                    name="➡️ De",
                    value=f"{before.channel.mention}",
                    inline=False,
                )
                
                embed.add_field(
                    name="⬅️ Vers",
                    value=f"{after.channel.mention}",
                    inline=False,
                )
            
            embed.set_footer(text=f"Nota Bot • {member.guild.name}")
            await self._send_log(member.guild, "log_voc", embed)
            
        except Exception as e:
            log.error(f"Error logging voice state: {e}")
        embed.add_field(name="Before", value=str(before.channel) if before.channel else "—", inline=True)
        embed.add_field(name="After", value=str(after.channel) if after.channel else "—", inline=True)
        await dispatch_log(self.bot, member.guild, "log_voc", embed)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(LogsCog(bot))  # type: ignore[arg-type]
