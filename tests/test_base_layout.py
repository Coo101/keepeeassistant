"""The shared layout on Bootstrap and HTMX (docs/SPEC.md, docs/ui-guidelines.md)."""

import re
from pathlib import Path

import pytest
from django.contrib import messages
from django.contrib.messages.storage.fallback import FallbackStorage
from django.template.loader import render_to_string
from django.test import Client, RequestFactory
from django.urls import reverse

from tests.factories import account_client

pytestmark = pytest.mark.django_db


def test_pages_load_the_vendored_assets_and_htmx_csrf_header() -> None:
    html = account_client().get(reverse("camp_list")).content.decode()
    assert "vendor/bootstrap/css/bootstrap.min.css" in html
    assert "vendor/bootstrap/js/bootstrap.bundle.min.js" in html
    assert "vendor/htmx/htmx.min.js" in html
    assert 'hx-headers=\'{"X-CSRFToken": "' in html
    assert 'id="main-nav"' in html


def test_navbar_marks_the_current_language() -> None:
    html = Client(headers={"accept-language": "en"}).get("/").content.decode()
    assert 'fw-bold" type="submit" name="language" value="en"' in html
    assert 'fw-bold" type="submit" name="language" value="nl"' not in html


def test_messages_render_as_dismissible_alerts() -> None:
    request = RequestFactory().get("/")
    request.session = {}
    request._messages = FallbackStorage(request)
    messages.error(request, "Something went wrong")
    messages.success(request, "Saved")

    html = render_to_string("components/messages.html", request=request)

    assert 'class="alert alert-danger alert-dismissible' in html
    assert 'class="alert alert-success alert-dismissible' in html
    assert "Something went wrong" in html
    assert 'data-bs-dismiss="alert"' in html


def test_messages_show_once_on_the_account_page() -> None:
    response = account_client().post(
        reverse("account"),
        {"first_name": "Kok", "last_name": "", "email": ""},
        headers={"accept-language": "en"},
        follow=True,
    )
    assert response.content.decode().count("Your details were saved.") == 1


def test_header_is_light_with_the_red_egg_icon() -> None:
    html = account_client().get(reverse("camp_list")).content.decode()
    assert "site-header" in html
    assert re.search(r'class="bi bi-egg-fried[^"]*brand-icon', html)
    assert "navbar-chiro" not in html
    assert 'data-bs-theme="dark"' not in html
    assert "🏕️" not in html


def test_old_navbar_rules_are_gone() -> None:
    css = (Path(__file__).resolve().parent.parent / "static/css/app.css").read_text(
        encoding="utf-8"
    )
    assert "navbar-chiro" not in css
    assert '[data-bs-theme="dark"]' not in css
    assert "rgba(255, 255, 255, 0.6)" not in css


def test_camp_list_has_one_h1_and_the_red_rule() -> None:
    html = account_client().get(reverse("camp_list")).content.decode()
    assert "page-rule" in html
    assert html.count("<h1") == 1


def test_navbar_marks_only_the_current_page() -> None:
    html = account_client().get(reverse("camp_list")).content.decode()
    assert f'href="{reverse("camp_list")}" aria-current="page"' in html
    assert f'href="{reverse("recipe_list")}" aria-current="page"' not in html
    assert html.count('aria-current="page"') == 1


def test_stylesheet_url_changes_with_the_file_in_debug(settings) -> None:
    from pages.templatetags.assets import asset

    settings.DEBUG = True
    assert re.fullmatch(r"/static/css/app\.css\?v=\d+", asset("css/app.css"))
    settings.DEBUG = False
    assert asset("css/app.css") == "/static/css/app.css"


def test_pages_link_the_versioned_stylesheet(settings) -> None:
    settings.DEBUG = True
    html = account_client().get(reverse("camp_list")).content.decode()
    assert re.search(r'href="/static/css/app\.css\?v=\d+"', html)


def test_footer_on_every_page_without_third_party_images() -> None:
    html = Client().get(reverse("home")).content.decode()
    footer = re.search(r"<footer[^>]*>(.*?)</footer>", html, re.S)
    assert footer is not None
    assert "d-print-none" in re.search(r"<footer[^>]*>", html).group(0)
    assert "<img" not in footer.group(1)
    assert "Buy me a beer" in footer.group(1)
    assert "bg-light" not in re.search(r"<footer[^>]*>", html).group(0)
    assert "btn-warning" not in footer.group(1)
    beer = next(
        link
        for link in re.findall(r"<a [^>]*>", footer.group(1))
        if "buymeacoffee" in link
    )
    assert "btn-outline-primary" in beer
    assert "btn-sm" in beer
    for link in re.findall(r"<a [^>]*>", footer.group(1)):
        assert 'rel="noopener noreferrer"' in link
    assert "<footer" in account_client().get(reverse("camp_list")).content.decode()


# ---------- The calm theme (docs/superpowers/specs/2026-12-01-calm-theme-design.md)

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "static" / "vendor" / "pt-sans"
FONT_FILES = [
    "pt-sans-latin-400-normal.woff2",
    "pt-sans-latin-400-italic.woff2",
    "pt-sans-latin-700-normal.woff2",
    "pt-sans-latin-ext-400-normal.woff2",
    "pt-sans-latin-ext-400-italic.woff2",
    "pt-sans-latin-ext-700-normal.woff2",
    "pt-sans-narrow-latin-700-normal.woff2",
    "pt-sans-narrow-latin-ext-700-normal.woff2",
]
TOKENS = {
    "--chiro-red": "#E1143C",
    "--chiro-navy": "#00124D",
    "--chiro-navy-hover": "#263668",
    "--chiro-navy-soft": "#EBECF1",
    "--chiro-sand": "#E4D096",
    "--chiro-sand-soft": "#F4ECD2",
    "--chiro-paper": "#FBF8F0",
    "--page": "#F7F7F5",
    "--surface": "#FFFFFF",
    "--line": "#E8E8E4",
    "--text": "#1F2A44",
    "--muted": "#4A5470",
}


def app_css() -> str:
    return (ROOT / "static" / "css" / "app.css").read_text(encoding="utf-8")


def test_fonts_are_vendored_with_their_licence() -> None:
    for name in [*FONT_FILES, "OFL.txt", "OFL-narrow.txt"]:
        assert (FONTS / name).is_file(), name
    assert "PT Sans" in (ROOT / "static" / "vendor" / "README.md").read_text(
        encoding="utf-8"
    )


def test_font_faces_cover_dutch_characters() -> None:
    faces = re.findall(r"@font-face\s*\{(.*?)\}", app_css(), re.S)
    assert len(faces) == len(FONT_FILES)
    for name in FONT_FILES:
        face = next(face for face in faces if name in face)
        assert "font-display: swap" in face
        assert "unicode-range: U+0000-00FF" in face or "latin-ext" in name
        if "latin-ext" in name:
            assert "unicode-range: U+0100-02BA" in face


def test_pages_preload_the_two_first_fonts() -> None:
    html = account_client().get(reverse("camp_list")).content.decode()
    preloads = re.findall(r'<link rel="preload"[^>]*>', html)
    for name in (
        "pt-sans-latin-400-normal.woff2",
        "pt-sans-narrow-latin-700-normal.woff2",
    ):
        link = next(link for link in preloads if name in link)
        assert 'as="font"' in link
        assert 'type="font/woff2"' in link
        assert "crossorigin" in link
    assert '<meta name="color-scheme" content="light">' in html


def test_theme_tokens() -> None:
    css = app_css()
    for token, value in TOKENS.items():
        assert f"{token}: {value};" in css, token
    for mapping in (
        "--bs-body-bg: var(--page);",
        "--bs-body-color: var(--text);",
        "--bs-secondary-color: var(--muted);",
        "--bs-heading-color: var(--chiro-navy);",
    ):
        assert mapping in css, mapping
    assert "--chiro-red-dark" not in css
    assert "--chiro-sand-faint" not in css


def test_page_transitions_respect_reduced_motion() -> None:
    css = app_css()
    motion = re.search(
        r"@media \(prefers-reduced-motion: no-preference\) \{(.*?)\n\}", css, re.S
    )
    assert motion is not None
    assert "@view-transition { navigation: auto; }" in motion.group(1)
    assert "animation-duration: 180ms" in motion.group(1)
    assert re.search(r"\.site-header \{[^}]*view-transition-name: site-header;", css)


def test_footer_sits_at_the_bottom_of_short_pages() -> None:
    """The body is a full-height column and main grows, so the footer ends at the
    bottom of the window on short pages and after the content on long ones."""
    html = Client().get(reverse("home")).content.decode()
    body = re.search(r"<body[^>]*>", html).group(0)
    for name in ("d-flex", "flex-column", "min-vh-100"):
        assert name in body
    assert "flex-fill" in re.search(r"<main[^>]*>", html).group(0)
    footer = re.search(r"<footer[^>]*>", html).group(0)
    assert "mt-auto" in footer
    assert "fixed-bottom" not in footer
