"""Temporary voice channels from a join hub."""

from __future__ import annotations

from typing import TYPE_CHECKING

import discord
from discord import app_commands
from discord.ext import commands

from bot.embeds import err_embed, ok_embed, panel_embed
from bot.modules_util import require_module_embed

if TYPE_CHECKING:
    from bot.core import NotaBot


class TempVoiceCog(commands.Cog):
    def __init__(self, bot: NotaBot) -> None:
        self.bot = bot

    @commands.Cog.listener()
    async def on_voice_state_update(
        self,
        member: discord.Member,
        before: discord.VoiceState,
        after: discord.VoiceState,
    ) -> None:
        if member.bot or not member.guild:
            return
        gid = member.guild.id
        from bot.modules_util import module_enabled

        if not await module_enabled(self.bot.db, gid, "fun"):
            return

        if before.channel:
            tv = await self.bot.db.get_temp_vc(before.channel.id)
            if tv and len(before.channel.members) == 0:
                try:
                    await before.channel.delete(reason="Temporary VC empty")
                except discord.HTTPException:
                    pass
                await self.bot.db.unregister_temp_vc(before.channel.id)

        if after.channel:
            settings = await self.bot.db.get_temp_vc_settings(gid)
            if not settings:
                return
            if after.channel.id != int(settings["hub_channel_id"]):
                return
            guild = member.guild
            cat = guild.get_channel(int(settings["category_id"]))
            if not isinstance(cat, discord.CategoryChannel):
                return
            overwrites: dict[discord.abc.Snowflake, discord.PermissionOverwrite] = {
                guild.default_role: discord.PermissionOverwrite(view_channel=True, connect=False),
                member: discord.PermissionOverwrite(
                    connect=True, manage_channels=True, move_members=True, speak=True
                ),
            }
            try:
                vc = await guild.create_voice_channel(
                    name=f"🔊 {member.display_name}",
                    category=cat,
                    overwrites=overwrites,
                )
                await self.bot.db.register_temp_vc(vc.id, gid, member.id, 0)
                await member.move_to(vc)
            except discord.HTTPException:
                pass

    tempvc = app_commands.Group(name="tempvc", description="Temporary voice channels")

    @tempvc.command(name="setup", description="Join hub → bot creates a private VC in this category")
    @app_commands.describe(
        hub="Voice channel users join to spawn their room",
        category="Category for new voice channels",
    )
    @app_commands.default_permissions(manage_channels=True)
    async def tempvc_setup(
        self,
        interaction: discord.Interaction,
        hub: discord.VoiceChannel,
        category: discord.CategoryChannel,
    ) -> None:
        assert interaction.guild
        emb = await require_module_embed(self.bot.db, interaction.guild.id, "fun")
        if emb:
            await interaction.response.send_message(embed=emb, ephemeral=True)
            return
        await self.bot.db.set_temp_vc_settings(interaction.guild.id, hub.id, category.id)
        await interaction.response.send_message(
            embed=panel_embed(
                "Temporary VC",
                f"Hub: {hub.mention}\nCategory: **{category.name}**\n\n"
                "Members who join the hub get their own channel (deleted when empty).",
                color=0x5865F2,
            ),
            ephemeral=True,
        )

    async def _owner_vc(
        self, interaction: discord.Interaction, channel: discord.VoiceChannel | None
    ) -> tuple[discord.VoiceChannel, dict] | tuple[None, None]:
        assert interaction.guild
        target = channel
        if target is None and isinstance(interaction.user, discord.Member):
            if interaction.user.voice and interaction.user.voice.channel:
                target = interaction.user.voice.channel
        if not target:
            return None, None
        row = await self.bot.db.get_temp_vc(target.id)
        if not row:
            return None, None
        if row["owner_id"] != interaction.user.id:
            if not interaction.permissions.manage_channels:
                return None, None
        return target, row

    @tempvc.command(name="rename", description="Rename your temporary VC")
    @app_commands.describe(name="New name", channel="Channel (default: your current VC)")
    async def tempvc_rename(
        self,
        interaction: discord.Interaction,
        name: app_commands.Range[str, 1, 80],
        channel: discord.VoiceChannel | None = None,
    ) -> None:
        vc, row = await self._owner_vc(interaction, channel)
        if not vc or not row:
            await interaction.response.send_message(
                embed=err_embed("Not your temp channel", "Join your temp VC or pick it explicitly."),
                ephemeral=True,
            )
            return
        if row["owner_id"] != interaction.user.id and not interaction.permissions.manage_channels:
            await interaction.response.send_message(
                embed=err_embed("Denied", "Only the owner or moderators can rename."),
                ephemeral=True,
            )
            return
        try:
            await vc.edit(name=name[:80])
        except discord.HTTPException:
            await interaction.response.send_message("Could not rename.", ephemeral=True)
            return
        await interaction.response.send_message(embed=ok_embed("Renamed", vc.jump_url), ephemeral=True)

    @tempvc.command(name="limit", description="User limit (0 = unlimited)")
    @app_commands.describe(limit="Max users", channel="Your temp VC")
    async def tempvc_limit(
        self,
        interaction: discord.Interaction,
        limit: app_commands.Range[int, 0, 99],
        channel: discord.VoiceChannel | None = None,
    ) -> None:
        vc, row = await self._owner_vc(interaction, channel)
        if not vc or not row:
            await interaction.response.send_message(
                embed=err_embed("Not your temp channel", "Join your temp VC first."),
                ephemeral=True,
            )
            return
        if row["owner_id"] != interaction.user.id and not interaction.permissions.manage_channels:
            await interaction.response.send_message(
                embed=err_embed("Denied", "Only the owner or moderators."),
                ephemeral=True,
            )
            return
        try:
            await vc.edit(user_limit=limit)
        except discord.HTTPException:
            await interaction.response.send_message("Could not update limit.", ephemeral=True)
            return
        await interaction.response.send_message(
            embed=ok_embed("Limit updated", str(limit)),
            ephemeral=True,
        )

    @tempvc.command(name="kick", description="Disconnect a member from your temp VC")
    @app_commands.describe(member="Member to disconnect", channel="Your temp VC")
    async def tempvc_kick(
        self,
        interaction: discord.Interaction,
        member: discord.Member,
        channel: discord.VoiceChannel | None = None,
    ) -> None:
        vc, row = await self._owner_vc(interaction, channel)
        if not vc or not row:
            await interaction.response.send_message(
                embed=err_embed("Not your temp channel", "Join your temp VC first."),
                ephemeral=True,
            )
            return
        if row["owner_id"] != interaction.user.id and not interaction.permissions.manage_channels:
            await interaction.response.send_message(
                embed=err_embed("Denied", "Only the owner or moderators."),
                ephemeral=True,
            )
            return
        if member.voice is None or member.voice.channel != vc:
            await interaction.response.send_message(
                "That member is not in this channel.", ephemeral=True
            )
            return
        try:
            await member.move_to(None)
        except discord.HTTPException:
            await interaction.response.send_message("Could not disconnect.", ephemeral=True)
            return
        await interaction.response.send_message(embed=ok_embed("Disconnected", member.mention), ephemeral=True)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(TempVoiceCog(bot))  # type: ignore[arg-type]
