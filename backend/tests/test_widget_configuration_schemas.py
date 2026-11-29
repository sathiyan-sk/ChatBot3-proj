from datetime import datetime, timezone
from types import SimpleNamespace
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.api.schemas.widgets import (
    CreateWidgetRequest,
    PublicWidgetConfigurationResponse,
    UpdateWidgetRequest,
)
from app.modules.widgets.application.services import WidgetApplicationService
from app.modules.widgets.domain.entities import Widget


def test_widget_create_and_update_accept_only_supported_themes():
    create_payload = {
        "application_id": uuid4(),
        "display_name": "Support",
        "theme": "dark",
    }
    update_payload = {
        "display_name": "Support",
        "theme": "light",
    }

    assert CreateWidgetRequest(**create_payload).theme == "dark"
    assert UpdateWidgetRequest(**update_payload).theme == "light"

    with pytest.raises(ValidationError):
        CreateWidgetRequest(**{**create_payload, "theme": "system"})

    with pytest.raises(ValidationError):
        UpdateWidgetRequest(**{**update_payload, "theme": "system"})


def test_widget_greeting_message_is_limited_to_1000_characters():
    valid_greeting = "A" * 1000
    create_payload = {
        "application_id": uuid4(),
        "display_name": "Support",
        "welcome_message": valid_greeting,
    }
    update_payload = {
        "display_name": "Support",
        "welcome_message": valid_greeting,
    }

    assert CreateWidgetRequest(**create_payload).welcome_message == valid_greeting
    assert UpdateWidgetRequest(**update_payload).welcome_message == valid_greeting

    with pytest.raises(ValidationError):
        CreateWidgetRequest(**{**create_payload, "welcome_message": valid_greeting + "A"})

    with pytest.raises(ValidationError):
        UpdateWidgetRequest(**{**update_payload, "welcome_message": valid_greeting + "A"})


def test_widget_appearance_options_default_and_validate():
    create_payload = {
        "application_id": uuid4(),
        "display_name": "Support",
    }
    assert CreateWidgetRequest(**create_payload).launcher_position == "right"
    assert CreateWidgetRequest(**create_payload).panel_size == "standard"
    assert CreateWidgetRequest(**create_payload).page_text_selection_enabled is True
    assert UpdateWidgetRequest(
        display_name="Support",
    ).page_text_selection_enabled is True

    custom_options = {
        **create_payload,
        "launcher_position": "left",
        "panel_size": "wide",
        "page_text_selection_enabled": False,
    }
    created = CreateWidgetRequest(**custom_options)
    assert created.launcher_position == "left"
    assert created.panel_size == "wide"
    assert created.page_text_selection_enabled is False
    assert UpdateWidgetRequest(
        display_name="Support",
        page_text_selection_enabled=False,
    ).page_text_selection_enabled is False

    with pytest.raises(ValidationError):
        CreateWidgetRequest(**{**create_payload, "launcher_position": "center"})
    with pytest.raises(ValidationError):
        UpdateWidgetRequest(
            display_name="Support",
            panel_size="huge",
        )


def test_widget_branding_launcher_and_bubble_options_validate():
    base_payload = {
        "application_id": uuid4(),
        "display_name": "Support",
    }

    defaults = CreateWidgetRequest(**base_payload)
    assert defaults.launcher_shape == "circle"
    assert defaults.launcher_icon == "chat"
    assert defaults.avatar_url is None
    assert defaults.user_bubble_color is None
    assert defaults.assistant_bubble_color is None

    options = {
        "launcher_shape": "rounded_square",
        "launcher_icon": "headset",
        "avatar_url": "https://cdn.example.com/support.png",
        "user_bubble_color": "#abc",
        "assistant_bubble_color": "#123456",
    }
    created = CreateWidgetRequest(**{**base_payload, **options})
    assert created.launcher_shape == "rounded_square"
    assert created.launcher_icon == "headset"
    assert created.avatar_url == options["avatar_url"]
    assert created.user_bubble_color == "#AABBCC"
    assert created.assistant_bubble_color == "#123456"

    updated = UpdateWidgetRequest(display_name="Support", **options)
    assert updated.launcher_shape == "rounded_square"
    assert updated.launcher_icon == "headset"
    assert updated.user_bubble_color == "#AABBCC"

    invalid_options = (
        {"launcher_shape": "triangle"},
        {"launcher_icon": "external-url"},
        {"avatar_url": "http://cdn.example.com/support.png"},
        {"avatar_url": "https://user:password@cdn.example.com/support.png"},
        {"avatar_url": "https://cdn.example.com:70000/support.png"},
        {"avatar_url": "https://cdn example.com/support.png"},
        {"user_bubble_color": "red"},
        {"assistant_bubble_color": "#12"},
    )
    for invalid in invalid_options:
        with pytest.raises(ValidationError):
            CreateWidgetRequest(**{**base_payload, **invalid})
        with pytest.raises(ValidationError):
            UpdateWidgetRequest(display_name="Support", **invalid)


def test_public_widget_configuration_includes_layout_options():
    now = datetime.now(timezone.utc)
    widget = Widget(
        id=uuid4(),
        application_id=uuid4(),
        display_name="Support",
        public_key="wgt_pub_test",
        theme="dark",
        launcher_position="left",
        panel_size="wide",
        launcher_label="Help",
        welcome_message=None,
        placeholder_text=None,
        accent_color=None,
        starter_prompts=[],
        is_enabled=True,
        page_text_selection_enabled=False,
        created_at=now,
        updated_at=now,
        launcher_shape="pill",
        launcher_icon="sparkles",
        avatar_url="https://cdn.example.com/support.png",
        user_bubble_color="#123456",
        assistant_bubble_color="#ABCDEF",
    )
    service = WidgetApplicationService(
        widget_repository=SimpleNamespace(
            get_by_public_key=lambda _key: widget,
        )
    )

    config = service.get_public_configuration("wgt_pub_test")

    assert config["launcher_position"] == "left"
    assert config["panel_size"] == "wide"
    assert config["page_text_selection_enabled"] is False
    assert config["launcher_shape"] == "pill"
    assert config["launcher_icon"] == "sparkles"
    assert config["avatar_url"] == "https://cdn.example.com/support.png"
    assert config["user_bubble_color"] == "#123456"
    assert config["assistant_bubble_color"] == "#ABCDEF"
    public_response = PublicWidgetConfigurationResponse(
        **config,
        lead_consent_text="Consent text",
        lead_consent_text_version="1",
    )
    assert public_response.page_text_selection_enabled is False
    assert public_response.launcher_shape == "pill"
    assert public_response.launcher_icon == "sparkles"
    assert public_response.avatar_url == "https://cdn.example.com/support.png"
    assert public_response.user_bubble_color == "#123456"
    assert public_response.assistant_bubble_color == "#ABCDEF"

    with pytest.raises(ValidationError):
        PublicWidgetConfigurationResponse(
            **{
                key: value
                for key, value in config.items()
                if key != "page_text_selection_enabled"
            },
            lead_consent_text="Consent text",
            lead_consent_text_version="1",
        )
