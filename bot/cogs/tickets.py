"""
SYSTÈME DE TICKETS V2 - Refonte Complète Type DraftBot
Interface propre, permissions correctes, transcripts complets
"""

from __future__ import annotations

import io
import logging
import re
from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any, Optional

import discord
from discord import app_commands
from discord.ext import commands

from bot.embeds import (
    SUCCESS, ERROR, INFO, ACCENT, ICON, GOLD, CYAN
)

if TYPE_CHECKING:
    from bot.core import NotaBot

log = logging.getLogger("notabot.tickets")

TICKET_PANEL_ID = "notabot_ticket_panel_v2"
TICKET_BUTTONS_ID = "notabot_ticket_buttons_v2"


def _safe_channel_name(name: str, max_len: int = 90) -> str:
    """Créer un nom de salon propre (alphanumériques et tirets)."""
    safe = re.sub(r"[^a-z0-9\-]", "", name.lower())[:max_len]
    return safe or "ticket"


async def _create_transcript(channel: discord.TextChannel, limit: int = 200) -> str:
    """Créer un transcript texte du canal."""
    lines = ["=" * 60, f"TICKET TRANSCRIPT: {channel.name}", f"Created: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}", "=" * 60, ""]
    
    async for msg in channel.history(limit=limit, oldest_first=True):
        ts = msg.created_at.strftime("%H:%M:%S")
        author = f"{msg.author.name}#{msg.author.discriminator} ({msg.author.id})"
        
        # Contenu principal
        if msg.content:
            lines.append(f"[{ts}] {author}: {msg.content}")
        
        # Embeds
        if msg.embeds:
            for embed in msg.embeds:
                if embed.description:
                    lines.append(f"[{ts}] {author} [EMBED]: {embed.description[:100]}")
        
        # Pièces jointes
        if msg.attachments:
            for att in msg.attachments:
                lines.append(f"[{ts}] {author} [FILE]: {att.filename}")
    
    return "\n".join(lines)


class TicketTypeView(discord.ui.View):
    """Vue pour choisir le type de ticket."""
    
    def __init__(self) -> None:
        super().__init__(timeout=60)
        self.ticket_type: str | None = None
    
    @discord.ui.button(label="Support", style=discord.ButtonStyle.primary, emoji="🆘")
    async def support_btn(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        self.ticket_type = "support"
        await interaction.response.send_modal(TicketModal(ticket_type="support"))
        self.stop()
    
    @discord.ui.button(label="Report", style=discord.ButtonStyle.danger, emoji="🚨")
    async def report_btn(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        self.ticket_type = "report"
        await interaction.response.send_modal(TicketModal(ticket_type="report"))
        self.stop()
    
    @discord.ui.button(label="Appeal", style=discord.ButtonStyle.secondary, emoji="⚖️")
    async def appeal_btn(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        self.ticket_type = "appeal"
        await interaction.response.send_modal(TicketModal(ticket_type="appeal"))
        self.stop()
    
    @discord.ui.button(label="Other", style=discord.ButtonStyle.secondary, emoji="❓")
    async def other_btn(self, interaction: discord.Interaction, button: discord.ui.Button) -> None:
        self.ticket_type = "other"
        await interaction.response.send_modal(TicketModal(ticket_type="other"))
        self.stop()


class TicketModal(discord.ui.Modal, title="Create a Ticket"):
    """Modal pour créer un ticket avec raison."""
    
    reason = discord.ui.TextInput(
        label="Describe your issue",
        placeholder="Please describe your problem or request in detail...",
        min_length=10,
        max_length=400,
        style=discord.TextStyle.paragraph,
    )
    
    def __init__(self, ticket_type: str = "support") -> None:
        super().__init__()
        self.ticket_type = ticket_type
    
    async def on_submit(self, interaction: discord.Interaction) -> None:
        """Soumettre le formulaire et créer le ticket."""
        await _create_ticket_channel(interaction, str(self.reason.value), self.ticket_type)


class TicketPanelView(discord.ui.View):
    """Vue du panneau de création de ticket (vue persistante)."""
    
    def __init__(self) -> None:
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Create a Ticket",
        style=discord.ButtonStyle.success,
        emoji="🎫",
        custom_id=f"{TICKET_PANEL_ID}:create",
    )
    async def create_ticket_btn(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ) -> None:
        """Ouvrir le sélecteur de type de ticket."""
        view = TicketTypeView()
        await interaction.response.send_message(
            "**Choose a ticket type:**\n\n🆘 **Support** - Get help with a problem\n🚨 **Report** - Report a user or issue\n⚖️ **Appeal** - Appeal a decision\n❓ **Other** - Something else",
            view=view,
            ephemeral=True,
        )


class TicketButtonsView(discord.ui.View):
    """Boutons dans le salon de ticket."""
    
    def __init__(self, ticket_channel_id: int) -> None:
        super().__init__(timeout=None)
        self.ticket_channel_id = ticket_channel_id

    async def _check_staff(self, interaction: discord.Interaction) -> bool:
        """Vérifier si l'utilisateur est staff."""
        if not interaction.guild:
            return False
        
        # Vérifier owner du serveur
        if interaction.user.id == interaction.guild.owner_id:
            return True
        
        # Vérifier permission d'administrateur
        if isinstance(interaction.user, discord.Member):
            if interaction.user.guild_permissions.administrator:
                return True
            
            # Vérifier rôle staff
            db = getattr(interaction.client, "db", None)
            if db:
                settings = await db.get_ticket_settings(interaction.guild.id)
                staff_role_id = settings.get("support_role_id")
                if staff_role_id:
                    role = interaction.guild.get_role(int(staff_role_id))
                    if role and role in interaction.user.roles:
                        return True
        
        return False

    @discord.ui.button(
        label="Fermer",
        style=discord.ButtonStyle.danger,
        emoji="🔒",
        custom_id=f"{TICKET_BUTTONS_ID}:close",
        row=0,
    )
    async def close_ticket_btn(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ) -> None:
        """Fermer le ticket avec confirmation."""
        if not interaction.guild:
            return
        
        # Vérifier permissions
        channel = interaction.guild.get_channel(self.ticket_channel_id)
        if not channel or not isinstance(channel, discord.TextChannel):
            await interaction.response.send_message(
                f"Erreur : Canal non trouvé.",
                ephemeral=True,
            )
            return
        
        # Vérifier si créateur ou staff
        db = getattr(interaction.client, "db", None)
        if not db:
            return
        
        ticket = await db.get_ticket_by_channel(interaction.guild.id, self.ticket_channel_id)
        if not ticket:
            return
        
        is_creator = interaction.user.id == ticket["user_id"]
        is_staff = await self._check_staff(interaction)
        
        if not (is_creator or is_staff):
            await interaction.response.send_message(
                f"Vous n'avez pas la permission de fermer ce ticket.",
                ephemeral=True,
            )
            return
        
        # Confirmation
        embed = discord.Embed(
            title="Fermer le ticket ?",
            description="⚠️ Cette action est définitive. Le ticket sera archivé et la raison sera loggée.",
            color=0xFEE75C,
        )
        
        async def close_callback(confirm_interaction: discord.Interaction) -> None:
            """Fermer le ticket après confirmation."""
            await confirm_interaction.response.defer()
            
            try:
                # Créer le transcript
                transcript = await _create_transcript(channel, limit=200)
                
                # Sauvegarder le transcript
                await db.save_ticket_transcript(
                    interaction.guild.id,
                    self.ticket_channel_id,
                    transcript,
                )
                
                # Marquer comme fermé
                await db.close_ticket(
                    interaction.guild.id,
                    self.ticket_channel_id,
                    confirm_interaction.user.id,
                )
                
                # Envoyer notification
                close_embed = discord.Embed(
                    title=f"{ICON['success']} Ticket fermé",
                    description=f"Fermé par {confirm_interaction.user.mention}",
                    color=SUCCESS,
                )
                close_embed.set_footer(text=f"Nota Bot • {interaction.guild.name}")
                
                await channel.send(embed=close_embed)
                
                # Attendre un peu avant de supprimer
                await asyncio.sleep(2)
                
                # Supprimer le canal
                try:
                    await channel.delete(reason=f"Ticket fermé par {confirm_interaction.user}")
                except discord.HTTPException as e:
                    log.error(f"Cannot delete ticket channel: {e}")
                    
            except Exception as e:
                log.error(f"Error closing ticket: {e}")
                await confirm_interaction.followup.send(
                    f"Erreur lors de la fermeture : {str(e)}",
                    ephemeral=True,
                )
        
        async def cancel_callback(cancel_interaction: discord.Interaction) -> None:
            """Annuler la fermeture."""
            await cancel_interaction.response.defer()
        
        # Envoyer confirmation
        confirm_embed = discord.Embed(
            title="Confirmer la fermeture",
            description="Cliquez sur 'Confirmer' pour fermer définitivement ce ticket.",
            color=0xFEE75C,
        )
        
        view = discord.ui.View()
        confirm_btn = discord.ui.Button(
            label="Confirmer",
            style=discord.ButtonStyle.danger,
        )
        cancel_btn = discord.ui.Button(
            label="Annuler",
            style=discord.ButtonStyle.secondary,
        )
        
        confirm_btn.callback = close_callback
        cancel_btn.callback = cancel_callback
        
        view.add_item(confirm_btn)
        view.add_item(cancel_btn)
        
        await interaction.response.send_message(
            embed=confirm_embed,
            view=view,
            ephemeral=True,
        )

    @discord.ui.button(
        label="Ajouter",
        style=discord.ButtonStyle.primary,
        emoji="➕",
        custom_id=f"{TICKET_BUTTONS_ID}:add",
        row=0,
    )
    async def add_member_btn(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ) -> None:
        """Ajouter un membre au ticket."""
        if not interaction.guild:
            return
        
        # Vérification staff
        if not await self._check_staff(interaction):
            await interaction.response.send_message(
                "Seul le staff peut ajouter des membres.",
                ephemeral=True,
            )
            return
        
        # Modal pour sélectionner l'utilisateur
        class AddMemberModal(discord.ui.Modal, title="Ajouter un membre"):
            username = discord.ui.TextInput(
                label="Nom d'utilisateur ou ID",
                placeholder="Entrez le nom ou l'ID...",
                min_length=1,
                max_length=100,
            )
            
            async def on_submit(self, modal_interaction: discord.Interaction) -> None:
                """Ajouter le membre."""
                await modal_interaction.response.defer(ephemeral=True)
                
                query = str(self.username.value).strip()
                members = []
                
                try:
                    # Par ID
                    if query.isdigit():
                        member = await interaction.guild.fetch_member(int(query))
                        members = [member]
                    else:
                        # Par nom
                        members = [m for m in interaction.guild.members if query.lower() in m.name.lower()]
                finally:
                    pass
                
                if not members:
                    await modal_interaction.followup.send(
                        "Utilisateur non trouvé.",
                        ephemeral=True,
                    )
                    return
                
                member = members[0]
                channel = interaction.guild.get_channel(self.ticket_channel_id)
                
                if not channel:
                    return
                
                try:
                    await channel.set_permissions(
                        member,
                        view_channel=True,
                        send_messages=True,
                        read_message_history=True,
                    )
                    
                    await modal_interaction.followup.send(
                        f"{ICON['success']} {member.mention} ajouté au ticket.",
                        ephemeral=True,
                    )
                    
                except discord.HTTPException as e:
                    log.error(f"Cannot add member: {e}")
                    await modal_interaction.followup.send(
                        f"Erreur : {str(e)}",
                        ephemeral=True,
                    )
        
        await interaction.response.send_modal(AddMemberModal())

    @discord.ui.button(
        label="Retirer",
        style=discord.ButtonStyle.primary,
        emoji="➖",
        custom_id=f"{TICKET_BUTTONS_ID}:remove",
        row=0,
    )
    async def remove_member_btn(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ) -> None:
        """Retirer un membre du ticket."""
        if not interaction.guild:
            return
        
        # Vérification staff
        if not await self._check_staff(interaction):
            await interaction.response.send_message(
                "Seul le staff peut retirer des membres.",
                ephemeral=True,
            )
            return
        
        class RemoveMemberModal(discord.ui.Modal, title="Retirer un membre"):
            username = discord.ui.TextInput(
                label="Nom d'utilisateur ou ID",
                placeholder="Entrez le nom ou l'ID...",
                min_length=1,
                max_length=100,
            )
            
            async def on_submit(self, modal_interaction: discord.Interaction) -> None:
                """Retirer le membre."""
                await modal_interaction.response.defer(ephemeral=True)
                
                query = str(self.username.value).strip()
                members = []
                
                try:
                    if query.isdigit():
                        member = await interaction.guild.fetch_member(int(query))
                        members = [member]
                    else:
                        members = [m for m in interaction.guild.members if query.lower() in m.name.lower()]
                finally:
                    pass
                
                if not members:
                    await modal_interaction.followup.send(
                        "Utilisateur non trouvé.",
                        ephemeral=True,
                    )
                    return
                
                member = members[0]
                channel = interaction.guild.get_channel(self.ticket_channel_id)
                
                if not channel:
                    return
                
                try:
                    await channel.set_permissions(
                        member,
                        overwrite=None,
                    )
                    
                    await modal_interaction.followup.send(
                        f"{ICON['success']} {member.mention} retiré du ticket.",
                        ephemeral=True,
                    )
                    
                except discord.HTTPException as e:
                    log.error(f"Cannot remove member: {e}")
                    await modal_interaction.followup.send(
                        f"Erreur : {str(e)}",
                        ephemeral=True,
                    )
        
        await interaction.response.send_modal(RemoveMemberModal())

    @discord.ui.button(
        label="Claim",
        style=discord.ButtonStyle.success,
        emoji="🤝",
        custom_id=f"{TICKET_BUTTONS_ID}:claim",
        row=1,
    )
    async def claim_ticket_btn(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ) -> None:
        """Prendre en charge le ticket."""
        if not interaction.guild:
            return
        
        # Vérification staff
        if not await self._check_staff(interaction):
            await interaction.response.send_message(
                "Seul le staff peut claim des tickets.",
                ephemeral=True,
            )
            return
        
        db = getattr(interaction.client, "db", None)
        if not db:
            return
        
        channel = interaction.guild.get_channel(self.ticket_channel_id)
        if not channel:
            return
        
        try:
            # Sauvegarder qui a claim
            await db.claim_ticket(interaction.guild.id, self.ticket_channel_id, interaction.user.id)
            
            # Notifier
            embed = discord.Embed(
                title=f"{ICON['success']} Ticket claimé",
                description=f"Pris en charge par {interaction.user.mention}",
                color=SUCCESS,
            )
            embed.set_footer(text=f"Nota Bot • {interaction.guild.name}")
            
            await interaction.response.send_message(embed=embed)
            
        except Exception as e:
            log.error(f"Error claiming ticket: {e}")
            await interaction.response.send_message(
                f"Erreur : {str(e)}",
                ephemeral=True,
            )

    @discord.ui.button(
        label="Renommer",
        style=discord.ButtonStyle.secondary,
        emoji="✏️",
        custom_id=f"{TICKET_BUTTONS_ID}:rename",
        row=1,
    )
    async def rename_ticket_btn(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ) -> None:
        """Renommer le ticket."""
        if not interaction.guild:
            return
        
        # Vérification staff
        is_staff = await self._check_staff(interaction)
        
        channel = interaction.guild.get_channel(self.ticket_channel_id)
        if not channel or not isinstance(channel, discord.TextChannel):
            return
        
        db = getattr(interaction.client, "db", None)
        if not db:
            return
        
        ticket = await db.get_ticket_by_channel(interaction.guild.id, self.ticket_channel_id)
        if not ticket:
            return
        
        is_creator = interaction.user.id == ticket["user_id"]
        
        if not (is_creator or is_staff):
            await interaction.response.send_message(
                "Seul le créateur ou le staff peut renommer.",
                ephemeral=True,
            )
            return
        
        class RenameModal(discord.ui.Modal, title="Renommer le ticket"):
            new_name = discord.ui.TextInput(
                label="Nouveau nom",
                placeholder="Entrez le nouveau nom...",
                min_length=3,
                max_length=100,
            )
            
            async def on_submit(self, modal_interaction: discord.Interaction) -> None:
                """Renommer le canal."""
                await modal_interaction.response.defer(ephemeral=True)
                
                new_name = _safe_channel_name(str(self.new_name.value))
                
                try:
                    await channel.edit(name=new_name)
                    await modal_interaction.followup.send(
                        f"{ICON['success']} Ticket renommé en `{new_name}`",
                        ephemeral=True,
                    )
                except discord.HTTPException as e:
                    log.error(f"Cannot rename channel: {e}")
                    await modal_interaction.followup.send(
                        f"Erreur : {str(e)}",
                        ephemeral=True,
                    )
        
        await interaction.response.send_modal(RenameModal())


async def _create_ticket_channel(
    interaction: discord.Interaction,
    reason: str,
    ticket_type: str = "support",
) -> None:
    """Créer un nouveau canal de ticket."""
    assert interaction.guild and isinstance(interaction.user, discord.Member)
    
    guild = interaction.guild
    db = getattr(interaction.client, "db", None)
    
    if not db:
        await interaction.response.send_message(
            "Error: Database unavailable.",
            ephemeral=True,
        )
        return
    
    # Vérifier si l'utilisateur a déjà un ticket ouvert
    existing = await db.get_open_ticket(guild.id, interaction.user.id)
    if existing:
        ch = guild.get_channel(existing["channel_id"])
        if ch and isinstance(ch, discord.TextChannel):
            await interaction.response.send_message(
                f"Vous avez déjà un ticket ouvert : {ch.mention}",
                ephemeral=True,
            )
            return
    
    # Récupérer les paramètres
    settings = await db.get_ticket_settings(guild.id)
    category_id = settings.get("category_id")
    
    if not category_id:
        await interaction.response.send_message(
            f"Les tickets ne sont pas configurés. Contactez un admin.",
            ephemeral=True,
        )
        return
    
    category = guild.get_channel(int(category_id))
    if not isinstance(category, discord.CategoryChannel):
        await interaction.response.send_message(
            f"La catégorie de tickets est invalide.",
            ephemeral=True,
        )
        return
    
    # Créer les permissions
    overwrites = {
        guild.default_role: discord.PermissionOverwrite(view_channel=False),
        interaction.user: discord.PermissionOverwrite(
            view_channel=True,
            send_messages=True,
            read_message_history=True,
            attach_files=True,
        ),
        guild.me: discord.PermissionOverwrite(
            view_channel=True,
            send_messages=True,
            manage_channels=True,
            manage_messages=True,
        ),
    }
    
    # Ajouter le rôle staff s'il existe
    support_role_id = settings.get("support_role_id")
    if support_role_id:
        role = guild.get_role(int(support_role_id))
        if role:
            overwrites[role] = discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True,
                read_message_history=True,
            )
    
    # Créer le nom du canal
    channel_name = f"ticket-{_safe_channel_name(interaction.user.display_name)}"
    
    try:
        # Créer le canal
        channel = await guild.create_text_channel(
            name=channel_name[:100],
            category=category,
            overwrites=overwrites,
            reason=f"Ticket créé par {interaction.user}",
        )
        
        # Enregistrer en base de données
        await db.add_ticket(guild.id, interaction.user.id, channel.id)
        
        # Envoyer le message initial
        ticket_type_emoji = {
            "support": "🆘",
            "report": "🚨",
            "appeal": "⚖️",
            "other": "❓",
        }
        emoji = ticket_type_emoji.get(ticket_type, "🎫")
        
        welcome_embed = discord.Embed(
            title="🎫 New Ticket",
            description=f"Welcome {interaction.user.mention}!\n\nYour ticket has been successfully created.",
            color=ACCENT,
        )
        welcome_embed.add_field(
            name="📂 Type",
            value=f"{emoji} {ticket_type.capitalize()}",
            inline=True,
        )
        welcome_embed.add_field(
            name="📊 Status",
            value="🕐 Waiting for support",
            inline=True,
        )
        welcome_embed.add_field(
            name="📝 Description",
            value=reason[:1024],
            inline=False,
        )
        welcome_embed.set_footer(text=f"Nota Bot • {guild.name}")
        
        await channel.send(
            embed=welcome_embed,
            view=TicketButtonsView(channel.id),
        )
        
        # Confirmation à l'utilisateur
        await interaction.response.send_message(
            f"Ticket créé ! {channel.mention}",
            ephemeral=True,
        )
        
        log.info(f"Ticket created: {channel.id} by {interaction.user.id}")
        
    except discord.HTTPException as e:
        log.error(f"Cannot create ticket channel: {e}")
        await interaction.response.send_message(
            f"Erreur lors de la création : {str(e)}",
            ephemeral=True,
        )


import asyncio


class TicketsCog(commands.Cog):
    """Système de tickets complet."""
    
    def __init__(self, bot: NotaBot) -> None:
        self.bot = bot
        log.info("Tickets cog initialized")

    @app_commands.command(name="ticket", description="Commandes de tickets")
    @app_commands.default_permissions(administrator=True)
    async def ticket_group(self, interaction: discord.Interaction) -> None:
        """Placeholder pour les sous-commandes."""
        await interaction.response.defer(ephemeral=True)

    @app_commands.command(name="ticketsetup", description="Configurer le système de tickets")
    @app_commands.describe(
        category="Catégorie pour les tickets",
        support_role="Rôle du staff (optionnel)",
        panel_channel="Salon pour le panneau de création",
    )
    @app_commands.default_permissions(administrator=True)
    async def ticketsetup_cmd(
        self,
        interaction: discord.Interaction,
        category: discord.CategoryChannel,
        support_role: discord.Role | None = None,
        panel_channel: discord.TextChannel | None = None,
    ) -> None:
        """Configurer les tickets."""
        assert interaction.guild
        
        db = self.bot.db
        
        try:
            await db.set_ticket_settings(
                interaction.guild.id,
                category_id=category.id,
                support_role_id=support_role.id if support_role else None,
            )
            
            # Envoyer le panneau
            if panel_channel:
                embed = discord.Embed(
                    title="🎫 Système de Support",
                    description="Cliquez sur le bouton ci-dessous pour créer un ticket. Un staff vous répondra rapidement.",
                    color=ACCENT,
                )
                embed.set_footer(text=f"Nota Bot • {interaction.guild.name}")
                
                try:
                    await panel_channel.send(
                        embed=embed,
                        view=TicketPanelView(),
                    )
                except discord.HTTPException as e:
                    log.error(f"Cannot send panel: {e}")
            
            # Confirmation
            embed = discord.Embed(
                title=f"{ICON['success']} Tickets configurés",
                description=f"**Catégorie :** {category.mention}\n" +
                           (f"**Rôle staff :** {support_role.mention}\n" if support_role else "") +
                           (f"**Panneau :** {panel_channel.mention}\n" if panel_channel else ""),
                color=SUCCESS,
            )
            embed.set_footer(text=f"Nota Bot • {interaction.guild.name}")
            
            await interaction.response.send_message(embed=embed, ephemeral=True)
            log.info(f"Tickets setup on guild {interaction.guild.id}")
            
        except Exception as e:
            log.error(f"Error setting up tickets: {e}")
            await interaction.response.send_message(
                f"Erreur : {str(e)}",
                ephemeral=True,
            )

    @app_commands.command(name="ticketpanel", description="Envoyer le panneau de tickets")
    @app_commands.describe(channel="Salon où envoyer le panneau")
    @app_commands.default_permissions(administrator=True)
    async def ticketpanel_cmd(
        self,
        interaction: discord.Interaction,
        channel: discord.TextChannel,
    ) -> None:
        """Envoyer le panneau de création dans un salon."""
        assert interaction.guild
        
        try:
            embed = discord.Embed(
                title="🎫 Centre de Support",
                description="Cliquez sur le bouton pour ouvrir un ticket de support. Notre équipe vous aidera au plus vite !",
                color=ACCENT,
            )
            embed.set_footer(text=f"Nota Bot • {interaction.guild.name}")
            
            await channel.send(
                embed=embed,
                view=TicketPanelView(),
            )
            
            await interaction.response.send_message(
                f"{ICON['success']} Panneau envoyé !",
                ephemeral=True,
            )
            
        except discord.HTTPException as e:
            log.error(f"Cannot send panel: {e}")
            await interaction.response.send_message(
                f"Erreur : {str(e)}",
                ephemeral=True,
            )

    @app_commands.command(name="tickettranscript", description="Télécharger le transcript du ticket")
    @app_commands.default_permissions(administrator=True)
    async def tickettranscript_cmd(self, interaction: discord.Interaction) -> None:
        """Télécharger le transcript du ticket actuel."""
        if not interaction.channel or not isinstance(interaction.channel, discord.TextChannel):
            await interaction.response.send_message(
                "Cette commande doit être utilisée dans un canal de ticket.",
                ephemeral=True,
            )
            return
        
        try:
            transcript = await _create_transcript(interaction.channel, limit=200)
            
            # Créer un fichier
            file = discord.File(
                io.StringIO(transcript),
                filename=f"transcript-{interaction.channel.name}.txt",
            )
            
            await interaction.response.send_message(
                file=file,
                ephemeral=True,
            )
            
        except Exception as e:
            log.error(f"Error creating transcript: {e}")
            await interaction.response.send_message(
                f"Erreur : {str(e)}",
                ephemeral=True,
            )


async def setup(bot: NotaBot) -> None:
    """Charger le cog de tickets."""
    await bot.add_cog(TicketsCog(bot))
