"""Reusable UI views and buttons for consistent UX."""

from __future__ import annotations

from typing import Any, Callable, Optional

import discord
from discord.ext import commands

from bot.embeds import ACCENT, ICON, err_embed, ok_embed


class ConfirmView(discord.ui.View):
    """Confirmation dialog with Yes/No buttons."""

    def __init__(
        self,
        *,
        timeout: float = 30.0,
        user: discord.Member | discord.User | None = None,
    ):
        super().__init__(timeout=timeout)
        self.result: bool | None = None
        self.user = user

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if self.user and interaction.user != self.user:
            await interaction.response.send_message(
                "❌ You're not allowed to use this button.",
                ephemeral=True,
            )
            return False
        return True

    @discord.ui.button(label="Confirm", style=discord.ButtonStyle.green, emoji="✅")
    async def confirm(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ) -> None:
        self.result = True
        self.stop()
        await interaction.response.defer()

    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.red, emoji="❌")
    async def cancel(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ) -> None:
        self.result = False
        self.stop()
        await interaction.response.defer()


class PaginationView(discord.ui.View):
    """Page navigation for paginated embeds."""

    def __init__(
        self,
        *,
        pages: list[discord.Embed],
        user: discord.Member | discord.User | None = None,
        timeout: float = 300.0,
    ):
        super().__init__(timeout=timeout)
        self.pages = pages
        self.user = user
        self.current_page = 0

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if self.user and interaction.user != self.user:
            await interaction.response.send_message(
                "❌ You're not allowed to use this button.",
                ephemeral=True,
            )
            return False
        return True

    def update_buttons(self) -> None:
        """Enable/disable pagination buttons based on current page."""
        first_btn: discord.ui.Button | None = None
        prev_btn: discord.ui.Button | None = None
        next_btn: discord.ui.Button | None = None
        last_btn: discord.ui.Button | None = None

        for item in self.children:
            if isinstance(item, discord.ui.Button):
                if item.custom_id == "pagination:first":
                    first_btn = item
                elif item.custom_id == "pagination:prev":
                    prev_btn = item
                elif item.custom_id == "pagination:next":
                    next_btn = item
                elif item.custom_id == "pagination:last":
                    last_btn = item

        is_first = self.current_page == 0
        is_last = self.current_page == len(self.pages) - 1

        if first_btn:
            first_btn.disabled = is_first
        if prev_btn:
            prev_btn.disabled = is_first
        if next_btn:
            next_btn.disabled = is_last
        if last_btn:
            last_btn.disabled = is_last

    def get_embed(self) -> discord.Embed:
        """Get current page embed with page info."""
        embed = self.pages[self.current_page]
        embed.set_footer(
            text=f"Page {self.current_page + 1}/{len(self.pages)} • {embed.footer.text if embed.footer else 'Nota Bot'}",
        )
        return embed

    @discord.ui.button(
        label="",
        style=discord.ButtonStyle.secondary,
        emoji="⏮️",
        custom_id="pagination:first",
    )
    async def first_page(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ) -> None:
        self.current_page = 0
        self.update_buttons()
        await interaction.response.edit_message(
            embed=self.get_embed(),
            view=self,
        )

    @discord.ui.button(
        label="",
        style=discord.ButtonStyle.secondary,
        emoji="◀️",
        custom_id="pagination:prev",
    )
    async def prev_page(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ) -> None:
        self.current_page = max(0, self.current_page - 1)
        self.update_buttons()
        await interaction.response.edit_message(
            embed=self.get_embed(),
            view=self,
        )

    @discord.ui.button(
        label="",
        style=discord.ButtonStyle.secondary,
        emoji="▶️",
        custom_id="pagination:next",
    )
    async def next_page(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ) -> None:
        self.current_page = min(len(self.pages) - 1, self.current_page + 1)
        self.update_buttons()
        await interaction.response.edit_message(
            embed=self.get_embed(),
            view=self,
        )

    @discord.ui.button(
        label="",
        style=discord.ButtonStyle.secondary,
        emoji="⏭️",
        custom_id="pagination:last",
    )
    async def last_page(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ) -> None:
        self.current_page = len(self.pages) - 1
        self.update_buttons()
        await interaction.response.edit_message(
            embed=self.get_embed(),
            view=self,
        )


class DeleteConfirmView(discord.ui.View):
    """Confirmation for deletion with 'Are you sure?' safety."""

    def __init__(
        self,
        *,
        timeout: float = 30.0,
        user: discord.Member | discord.User | None = None,
    ):
        super().__init__(timeout=timeout)
        self.result: bool | None = None
        self.user = user

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if self.user and interaction.user != self.user:
            await interaction.response.send_message(
                "❌ You're not allowed to use this button.",
                ephemeral=True,
            )
            return False
        return True

    @discord.ui.button(
        label="Yes, delete",
        style=discord.ButtonStyle.danger,
        emoji="🗑️",
    )
    async def confirm(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ) -> None:
        self.result = True
        self.stop()
        await interaction.response.defer()

    @discord.ui.button(
        label="Keep it",
        style=discord.ButtonStyle.secondary,
        emoji="✋",
    )
    async def cancel(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ) -> None:
        self.result = False
        self.stop()
        await interaction.response.defer()


class SelectButtonView(discord.ui.View):
    """Select from multiple options via buttons."""

    def __init__(
        self,
        *,
        options: list[tuple[str, Any]],
        user: discord.Member | discord.User | None = None,
        timeout: float = 60.0,
    ):
        """
        Args:
            options: List of (label, value) tuples
            user: Only this user can interact
            timeout: View timeout in seconds
        """
        super().__init__(timeout=timeout)
        self.selected_value: Any | None = None
        self.user = user
        self.options = options

        # Add buttons for each option
        for i, (label, _) in enumerate(options):
            button = discord.ui.Button(
                label=label[:80],  # Discord label limit
                style=discord.ButtonStyle.primary,
                custom_id=f"select:{i}",
            )
            button.callback = self._make_callback(i)
            self.add_item(button)

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if self.user and interaction.user != self.user:
            await interaction.response.send_message(
                "❌ You're not allowed to use this button.",
                ephemeral=True,
            )
            return False
        return True

    def _make_callback(self, index: int) -> Callable:
        async def callback(interaction: discord.Interaction) -> None:
            self.selected_value = self.options[index][1]
            self.stop()
            await interaction.response.defer()

        return callback


class LinkButton(discord.ui.View):
    """Simple view with a single link button."""

    def __init__(
        self,
        *,
        label: str = "More Info",
        url: str,
        emoji: str | None = None,
    ):
        super().__init__()
        self.add_item(
            discord.ui.Button(
                label=label,
                url=url,
                style=discord.ButtonStyle.link,
                emoji=emoji,
            ),
        )


async def safe_edit(
    message: discord.Message,
    **kwargs: Any,
) -> None:
    """Safely edit a message, fallback if it fails."""
    try:
        await message.edit(**kwargs)
    except discord.HTTPException:
        pass


async def safe_delete(
    message: discord.Message,
) -> None:
    """Safely delete a message, fallback if it fails."""
    try:
        await message.delete()
    except discord.HTTPException:
        pass
