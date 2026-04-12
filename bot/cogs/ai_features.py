"""Optional OpenAI: /ask, channel summary, FAQ management, AI settings."""

from __future__ import annotations

from typing import TYPE_CHECKING

import discord
from discord import app_commands
from discord.ext import commands

from bot.embeds import err_embed, ok_embed, panel_embed
from bot.openai_client import chat_complete

if TYPE_CHECKING:
    from bot.core import NotaBot


class AIFeaturesCog(commands.Cog):
    def __init__(self, bot: NotaBot) -> None:
        self.bot = bot

    @app_commands.command(name="ask", description="Ask the server AI assistant (needs API key on host)")
    @app_commands.describe(question="Your question", tone="Optional style hint")
    async def ask_cmd(
        self,
        interaction: discord.Interaction,
        question: str,
        tone: str | None = None,
    ) -> None:
        assert interaction.guild
        await interaction.response.defer(ephemeral=True, thinking=True)
        settings = await self.bot.db.get_ai_settings(interaction.guild.id)
        rules = (settings.get("server_rules_context") or "").strip()
        tone_line = f"Tone: {tone}\n" if tone else ""
        sys_parts = [
            "You are a helpful Discord server assistant. Be concise and friendly.",
            tone_line,
        ]
        if rules:
            sys_parts.append("Server context / rules the user provided:\n" + rules[:3000])
        messages = [
            {"role": "system", "content": "\n".join(sys_parts)},
            {
                "role": "user",
                "content": f"User {interaction.user} asks: {question[:3500]}",
            },
        ]
        reply = await chat_complete(messages, max_tokens=600)
        if not reply:
            await interaction.followup.send(
                embed=err_embed(
                    "AI unavailable",
                    "The host must set `OPENAI_API_KEY` in `.env`, or the service returned an error.",
                ),
                ephemeral=True,
            )
            return
        await interaction.followup.send(
            embed=panel_embed("Assistant", reply[:3900], color=0x5865F2),
            ephemeral=True,
        )

    @app_commands.command(name="summary", description="Summarize recent messages in this channel")
    @app_commands.describe(limit="How many messages to read (max 100)")
    @app_commands.default_permissions(manage_messages=True)
    async def summary_cmd(
        self,
        interaction: discord.Interaction,
        limit: app_commands.Range[int, 5, 100] = 40,
    ) -> None:
        assert interaction.channel and isinstance(interaction.channel, discord.TextChannel)
        await interaction.response.defer(ephemeral=True, thinking=True)
        lines: list[str] = []
        async for msg in interaction.channel.history(limit=limit):
            if msg.author.bot:
                continue
            lines.append(f"{msg.author.display_name}: {msg.content[:200]}")
        text = "\n".join(reversed(lines))[:12000]
        if not text.strip():
            await interaction.followup.send("No messages to summarize.", ephemeral=True)
            return
        reply = await chat_complete(
            [
                {
                    "role": "system",
                    "content": "Summarize the following chat excerpt in 5-10 bullet points. Same language as messages.",
                },
                {"role": "user", "content": text},
            ],
            max_tokens=500,
        )
        if not reply:
            await interaction.followup.send(
                embed=err_embed("AI unavailable", "Check `OPENAI_API_KEY`."),
                ephemeral=True,
            )
            return
        await interaction.followup.send(
            embed=panel_embed(
                f"Summary · last ~{limit} messages",
                reply[:3900],
                color=0xEB459E,
            ),
            ephemeral=True,
        )

    faq = app_commands.Group(name="faq", description="Auto-reply FAQ triggers")

    @faq.command(name="add", description="Add or update a keyword → bot reply")
    @app_commands.describe(trigger="Single word or short phrase", response="What the bot should say")
    @app_commands.default_permissions(manage_guild=True)
    async def faq_add(
        self,
        interaction: discord.Interaction,
        trigger: str,
        response: str,
    ) -> None:
        assert interaction.guild
        await self.bot.db.add_faq(interaction.guild.id, trigger, response)
        await interaction.response.send_message(
            embed=ok_embed("FAQ saved", f"When someone says **{trigger}**, I'll reply."),
            ephemeral=True,
        )

    @faq.command(name="list", description="List FAQ triggers")
    @app_commands.default_permissions(manage_guild=True)
    async def faq_list(self, interaction: discord.Interaction) -> None:
        assert interaction.guild
        rows = await self.bot.db.list_faq(interaction.guild.id)
        if not rows:
            await interaction.response.send_message("No FAQ entries.", ephemeral=True)
            return
        body = "\n".join(f"• **{r['trigger_word']}** → {r['response'][:80]}…" for r in rows[:20])
        await interaction.response.send_message(
            embed=panel_embed("FAQ entries", body[:3900], color=0x99AAB5),
            ephemeral=True,
        )

    ai = app_commands.Group(name="ai", description="AI assistant settings")

    @ai.command(name="rules", description="Text the assistant uses as server context")
    @app_commands.describe(content="Rules, links, tone — or empty to clear")
    @app_commands.default_permissions(manage_guild=True)
    async def ai_rules(self, interaction: discord.Interaction, content: str | None = None) -> None:
        assert interaction.guild
        await self.bot.db.upsert_ai_settings(
            interaction.guild.id, server_rules_context=content or None
        )
        await interaction.response.send_message(
            embed=ok_embed("Saved", "Server context updated for `/ask`."),
            ephemeral=True,
        )

    @ai.command(name="moderation", description="Keyword moderation notify channel (see docs)")
    @app_commands.describe(
        enabled="Use extra moderation scanning",
        notify_channel="Staff channel for alerts",
    )
    @app_commands.default_permissions(manage_guild=True)
    async def ai_moderation(
        self,
        interaction: discord.Interaction,
        enabled: bool,
        notify_channel: discord.TextChannel | None = None,
    ) -> None:
        assert interaction.guild
        await self.bot.db.upsert_ai_settings(
            interaction.guild.id,
            mod_ai_enabled=1 if enabled else 0,
            mod_notify_channel_id=notify_channel.id if notify_channel else None,
        )
        await interaction.response.send_message(
            embed=ok_embed(
                "Moderation AI flags",
                "Matches a built-in severe keyword list. "
                "Configure delete vs notify in `/ai action`.",
            ),
            ephemeral=True,
        )

    @ai.command(name="action", description="What happens when a keyword match is found")
    @app_commands.describe(
        action="flag = notify only, delete = remove message",
    )
    @app_commands.choices(
        action=[
            app_commands.Choice(name="Flag (notify)", value="flag"),
            app_commands.Choice(name="Delete message", value="delete"),
        ]
    )
    @app_commands.default_permissions(manage_guild=True)
    async def ai_action(
        self,
        interaction: discord.Interaction,
        action: app_commands.Choice[str],
    ) -> None:
        assert interaction.guild
        await self.bot.db.upsert_ai_settings(interaction.guild.id, mod_action=action.value)
        await interaction.response.send_message(
            embed=ok_embed("Action updated", action.name),
            ephemeral=True,
        )


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(AIFeaturesCog(bot))  # type: ignore[arg-type]
