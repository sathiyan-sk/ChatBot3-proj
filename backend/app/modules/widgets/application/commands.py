from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID


@dataclass(slots=True, frozen=True)
class CreateWidgetCommand:
    application_id: UUID
    display_name: str
    theme: str
    launcher_position: str
    panel_size: str
    launcher_label: str | None
    welcome_message: str | None
    placeholder_text: str | None
    accent_color: str | None
    starter_prompts: list[str] | None
    is_enabled: bool
    page_text_selection_enabled: bool
    launcher_shape: str = "circle"
    launcher_icon: str = "chat"
    avatar_url: str | None = None
    user_bubble_color: str | None = None
    assistant_bubble_color: str | None = None


@dataclass(slots=True, frozen=True)
class UpdateWidgetCommand:
    widget_id: UUID
    display_name: str
    theme: str
    launcher_position: str
    panel_size: str
    launcher_label: str | None
    welcome_message: str | None
    placeholder_text: str | None
    accent_color: str | None
    starter_prompts: list[str] | None
    is_enabled: bool
    page_text_selection_enabled: bool
    launcher_shape: str = "circle"
    launcher_icon: str = "chat"
    avatar_url: str | None = None
    user_bubble_color: str | None = None
    assistant_bubble_color: str | None = None
