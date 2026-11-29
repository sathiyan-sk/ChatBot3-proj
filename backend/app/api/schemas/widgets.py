from __future__ import annotations

from datetime import datetime
from typing import Literal
from urllib.parse import urlsplit
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

WidgetTheme = Literal["light", "dark"]
WidgetLauncherPosition = Literal["left", "right"]
WidgetPanelSize = Literal["compact", "standard", "wide"]
WidgetLauncherShape = Literal["circle", "rounded_square", "pill"]
WidgetLauncherIcon = Literal["chat", "sparkles", "help", "headset"]


def _validate_widget_color(value: str | None) -> str | None:
    if value is None:
        return None
    normalized = value.strip().upper()
    if len(normalized) == 4 and normalized.startswith("#"):
        normalized = "#" + "".join(character * 2 for character in normalized[1:])
    if (
        len(normalized) != 7
        or normalized[0] != "#"
        or any(character not in "0123456789ABCDEF" for character in normalized[1:])
    ):
        raise ValueError("Color must be a valid #RRGGBB hex value.")
    return normalized


def _validate_avatar_url(value: str | None) -> str | None:
    if value is None:
        return None
    normalized = value.strip()
    if not normalized:
        return None
    if any(character.isspace() for character in normalized):
        raise ValueError("Avatar URL must be a valid HTTPS URL.")
    try:
        parsed = urlsplit(normalized)
        port = parsed.port
    except ValueError as exc:
        raise ValueError("Avatar URL must be a valid HTTPS URL.") from exc
    if (
        parsed.scheme.lower() != "https"
        or not parsed.hostname
        or port == 0
        or parsed.username is not None
        or parsed.password is not None
    ):
        raise ValueError("Avatar URL must be a valid HTTPS URL without credentials.")
    return normalized


class CreateWidgetRequest(BaseModel):
    application_id: UUID

    display_name: str = Field(
        ...,
        min_length=1,
        max_length=150,
    )

    theme: WidgetTheme = "light"
    launcher_position: WidgetLauncherPosition = "right"
    panel_size: WidgetPanelSize = "standard"
    launcher_shape: WidgetLauncherShape = "circle"
    launcher_icon: WidgetLauncherIcon = "chat"
    avatar_url: str | None = Field(default=None, max_length=2048)

    launcher_label: str | None = Field(
        default=None,
        max_length=100,
    )

    welcome_message: str | None = Field(default=None, max_length=1000)

    placeholder_text: str | None = Field(
        default=None,
        max_length=255,
    )

    accent_color: str | None = Field(
        default=None,
        max_length=20,
    )

    user_bubble_color: str | None = Field(default=None, max_length=20)
    assistant_bubble_color: str | None = Field(default=None, max_length=20)

    starter_prompts: list[str] | None = Field(
        default=None,
        max_length=20,
    )

    is_enabled: bool = True
    page_text_selection_enabled: bool = True

    @field_validator("accent_color", "user_bubble_color", "assistant_bubble_color")
    @classmethod
    def validate_colors(cls, value: str | None) -> str | None:
        return _validate_widget_color(value)

    @field_validator("avatar_url")
    @classmethod
    def validate_avatar_url(cls, value: str | None) -> str | None:
        return _validate_avatar_url(value)

    @field_validator("starter_prompts")
    @classmethod
    def validate_starter_prompts(
        cls,
        values: list[str] | None,
    ) -> list[str] | None:
        if values is None:
            return None
        if len(values) > 20 or any(len(prompt.strip()) > 200 for prompt in values):
            raise ValueError(
                "Provide at most 20 starter prompts, each 200 characters or fewer."
            )
        return values


class UpdateWidgetRequest(BaseModel):
    display_name: str = Field(
        ...,
        min_length=1,
        max_length=150,
    )

    theme: WidgetTheme = "light"
    launcher_position: WidgetLauncherPosition = "right"
    panel_size: WidgetPanelSize = "standard"
    launcher_shape: WidgetLauncherShape = "circle"
    launcher_icon: WidgetLauncherIcon = "chat"
    avatar_url: str | None = Field(default=None, max_length=2048)

    launcher_label: str | None = Field(
        default=None,
        max_length=100,
    )

    welcome_message: str | None = Field(default=None, max_length=1000)

    placeholder_text: str | None = Field(
        default=None,
        max_length=255,
    )

    accent_color: str | None = Field(
        default=None,
        max_length=20,
    )

    user_bubble_color: str | None = Field(default=None, max_length=20)
    assistant_bubble_color: str | None = Field(default=None, max_length=20)

    starter_prompts: list[str] | None = Field(
        default=None,
        max_length=20,
    )

    is_enabled: bool = True
    page_text_selection_enabled: bool = True

    @field_validator("accent_color", "user_bubble_color", "assistant_bubble_color")
    @classmethod
    def validate_colors(cls, value: str | None) -> str | None:
        return _validate_widget_color(value)

    @field_validator("avatar_url")
    @classmethod
    def validate_avatar_url(cls, value: str | None) -> str | None:
        return _validate_avatar_url(value)

    @field_validator("starter_prompts")
    @classmethod
    def validate_starter_prompts(
        cls,
        values: list[str] | None,
    ) -> list[str] | None:
        return CreateWidgetRequest.validate_starter_prompts(values)


class WidgetResponse(BaseModel):
    id: UUID
    application_id: UUID
    display_name: str
    public_key: str | None
    theme: str
    launcher_position: WidgetLauncherPosition = "right"
    panel_size: WidgetPanelSize = "standard"
    launcher_shape: WidgetLauncherShape = "circle"
    launcher_icon: WidgetLauncherIcon = "chat"
    avatar_url: str | None = None
    launcher_label: str | None
    welcome_message: str | None
    placeholder_text: str | None
    accent_color: str | None = None
    user_bubble_color: str | None = None
    assistant_bubble_color: str | None = None
    starter_prompts: list[str] | None = None
    is_enabled: bool
    page_text_selection_enabled: bool
    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True,
    }


class PublicWidgetConfigurationResponse(BaseModel):
    display_name: str
    theme: str
    launcher_position: WidgetLauncherPosition = "right"
    panel_size: WidgetPanelSize = "standard"
    launcher_shape: WidgetLauncherShape = "circle"
    launcher_icon: WidgetLauncherIcon = "chat"
    avatar_url: str | None = None
    launcher_label: str | None
    welcome_message: str | None
    placeholder_text: str | None
    accent_color: str | None = None
    user_bubble_color: str | None = None
    assistant_bubble_color: str | None = None
    starter_prompts: list[str] = Field(default_factory=list)
    lead_consent_text: str
    lead_consent_text_version: str
    is_enabled: bool
    page_text_selection_enabled: bool


class WidgetSessionRequest(BaseModel):
    conversation_identity: str = Field(..., min_length=1, max_length=255)


class WidgetSessionMessage(BaseModel):
    role: str
    content: str
    created_at: datetime


class WidgetSessionResponse(BaseModel):
    conversation_id: str
    messages: list[WidgetSessionMessage] = Field(default_factory=list)
