"""Public-facing Photo UI must stay image-only and visually restrained."""

from pathlib import Path

from fooocus_qwen import config

UI = config.PROJECT_ROOT / "fooocus_qwen" / "ui"


def test_public_title_is_photo_ui_in_both_languages():
    source = (UI / "i18n.py").read_text(encoding="utf-8")
    assert '"app_title": ("Photo UI", "Photo UI")' in source


def test_video_workspace_and_handoff_controls_are_hidden():
    app = (UI / "app.py").read_text(encoding="utf-8")
    generate = (UI / "tab_generate.py").read_text(encoding="utf-8")
    edit = (UI / "tab_edit.py").read_text(encoding="utf-8")
    assert 'id=layout.TAB_VIDEO, visible=False' in app
    assert generate.count('visible=False') >= 1
    assert edit.count('visible=False') >= 1


def test_photo_ui_theme_uses_neutral_flat_surfaces():
    css = (UI / "style.css").read_text(encoding="utf-8")
    assert "--button-primary-background-fill: #555555" in css
    assert "--color-accent: #888888" in css
    assert "input[type=\"range\"]" in css
    assert "box-shadow: none !important" in css


def test_translation_checkbox_is_named_model_translation_in_both_languages():
    generate = (UI / "tab_generate.py").read_text(encoding="utf-8")
    assert 'label="Перевод модели" if lang == "ru" else "Model translation"' in generate
    assert 'label=("Перевод модели", "Model translation")' in generate


def test_windows_installer_uses_public_project_name():
    installer = (config.PROJECT_ROOT / "install.bat").read_text(encoding="utf-8")
    assert "Photo UI - Windows installation" in installer
    assert "Fooocus Qwen - Windows installation" not in installer


def test_windows_installer_does_not_install_unused_video_engine():
    installer = (config.PROJECT_ROOT / "tools" / "install_windows.py").read_text(encoding="utf-8")
    assert '"--setup-video"' not in installer
