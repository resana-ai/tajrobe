import pytest
from pydantic import TypeAdapter, ValidationError
from tajrobe_api.config import Settings, settings
from tajrobe_api.services import rooms

link = TypeAdapter(rooms.MeetingLink)


@pytest.mark.parametrize(
    ("url", "kind"),
    [
        ("https://meet.google.com/abc-defg-hij", "google_meet"),
        ("https://us05web.zoom.us/j/81234567890?pwd=x", "zoom"),
        ("https://teams.live.com/meet/9312345678901", "teams"),
        ("https://www.skyroom.online/ch/someone/room", "other"),
    ],
)
def test_real_links_are_recognised(url: str, kind: str) -> None:
    assert link.validate_python(url) == url
    assert rooms.provider(url) == kind


@pytest.mark.parametrize(
    "url",
    [
        "http://meet.google.com/abc-defg-hij",
        "https://meet.google.com/",
        "https://zoom.us/signin",
        "https://user:pw@example.com/room",
        "https://example.com/a room",
        "javascript:alert(1)",
    ],
)
def test_what_is_not_a_room_is_refused(url: str) -> None:
    with pytest.raises(ValidationError):
        link.validate_python(url)


def test_a_lookalike_host_is_not_called_google() -> None:
    assert rooms.provider("https://meet.google.com.evil.example/abc-defg-hij") == "other"


def test_every_room_is_its_own(monkeypatch: pytest.MonkeyPatch) -> None:
    assert rooms.new_room() is None
    monkeypatch.setattr(settings, "jitsi_base_url", "https://meet.example.org")
    first, second = rooms.new_room(), rooms.new_room()
    assert first != second
    assert rooms.provider(first) == "jitsi"
    assert not rooms.is_automatic("https://meet.example.org/another-room")


def test_the_jitsi_address_must_be_https(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TAJROBE_JITSI_BASE_URL", "http://meet.example.org")
    with pytest.raises(ValidationError):
        Settings()
