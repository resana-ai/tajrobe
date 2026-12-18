"""Where a session takes place.

With a Jitsi server configured, every session gets a room of its own; the address is the key to it,
so it is random, never derived from an id, and renewed when the session moves. A mentor who prefers
Google Meet, Zoom, Teams or another service gives their own link instead.
"""

import re
import secrets
from typing import Annotated, Literal
from urllib.parse import urlsplit

from pydantic import AfterValidator
from tajrobe_api.config import settings

Provider = Literal["jitsi", "google_meet", "zoom", "teams", "other"]

_KNOWN: tuple[tuple[Provider, re.Pattern[str], re.Pattern[str]], ...] = (
    ("google_meet", re.compile(r"meet\.google\.com"), re.compile(r"/[a-z]{3}-[a-z]{4}-[a-z]{3}/?")),
    ("zoom", re.compile(r"(?:[a-z0-9-]+\.)*zoom\.us"), re.compile(r"/(?:j/\d{9,11}|my/[\w.-]+)/?")),
    (
        "teams",
        re.compile(r"teams\.(?:live|microsoft)\.com"),
        re.compile(r"/(?:meet/\d{7,20}|l/meetup-join/.+)"),
    ),
)


def automatic() -> bool:
    return bool(settings.jitsi_base_url)


def new_room() -> str | None:
    if not automatic():
        return None
    return f"{settings.jitsi_base_url}/tajrobe-{secrets.token_urlsafe(24)}"


def is_automatic(url: str | None) -> bool:
    return bool(url and automatic() and url.startswith(f"{settings.jitsi_base_url}/tajrobe-"))


def provider(url: str | None) -> Provider | None:
    if not url:
        return None
    if is_automatic(url):
        return "jitsi"
    host = (urlsplit(url).hostname or "").lower()
    return next((name for name, hosts, _ in _KNOWN if hosts.fullmatch(host)), "other")


def _checked(value: str) -> str:
    """Refuse what cannot be a room: a service's home page, credentials in the address, control characters."""
    if value == "":
        return value
    parts = urlsplit(value)
    if (
        parts.scheme != "https"
        or not parts.hostname
        or parts.username is not None
        or any(ord(c) <= 32 or ord(c) == 127 or c == "\\" for c in value)
    ):
        raise ValueError("give the https address of a meeting room")
    for name, hosts, path in _KNOWN:
        if hosts.fullmatch(parts.hostname.lower()) and not path.fullmatch(parts.path):
            raise ValueError(f"this is not a {name} meeting link")
    return value


MeetingLink = Annotated[str, AfterValidator(_checked)]
