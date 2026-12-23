"""Requests that name the service, against recorded channel names."""
from unittest.mock import patch

import pytest
from mediavocab import MediaType, Signals

from ovos_media_provider_somafm import SomaFMMediaProvider

CHANNELS = ["Groove Salad", "Groove Salad Classic", "Metal Detector", "Lush", "Secret Agent"]


class Channel:
    genre = description = dj = ""

    def __init__(self, title):
        self.title = title


def ask(title, lang="en-US", medium=MediaType.RADIO):
    from mediavocab import Release, Work
    with patch("ovos_media_provider_somafm.get_stations", return_value=[Channel(c) for c in CHANNELS]), \
            patch("ovos_media_provider_somafm.station_to_releases", side_effect=lambda s: [
                Release(work=Work(title=s.title, media_type=MediaType.RADIO), uri="http://" + s.title)]):
        return {r.work.title: r.match_confidence
                for r in SomaFMMediaProvider().search(Signals(title=title, medium=medium), lang=lang)}


@pytest.mark.parametrize("lang,title", [
    ("en-US", "soma fm"), ("en-US", "somafm"), ("en-US", "soma fm radio"),
    ("fr-FR", "radio soma fm"), ("gl-ES", "radio somafm"), ("eu-ES", "soma fm irrati"),
    ("pt-PT", "soma fm"), ("de-DE", "SomaFM"),
])
def test_the_service_alone_gets_all_channels(lang, title):
    assert ask(title, lang) == dict.fromkeys(CHANNELS, 0.9)


@pytest.mark.parametrize("lang,title,channel", [
    ("en-US", "groove salad on soma fm", "Groove Salad"),
    ("en-US", "groove salad classic on soma fm", "Groove Salad Classic"),
    ("en-US", "soma fm metal detector radio", "Metal Detector"),
    ("pt-PT", "groove salad na soma fm", "Groove Salad"),
    ("de-DE", "secret agent auf soma fm", "Secret Agent"),
])
def test_the_channel_of_the_service(lang, title, channel):
    assert ask(title, lang) == {channel: 0.9}


def test_an_unknown_name_with_the_service():
    # a radio request still wants the service; a song request does not
    assert ask("la radio soma fm", "es-ES") == dict.fromkeys(CHANNELS, 0.9)
    assert ask("bohemian rhapsody on soma fm", medium=MediaType.MUSIC) == {}


def test_without_the_service_the_channel_name_must_fit():
    assert list(ask("secret agent")) == ["Secret Agent"]
    assert ask("lush life", medium=MediaType.MUSIC) == {}


def test_a_request_without_a_name_stays_unscored():
    """An older pipeline sends the same signal for "play the news"."""
    assert set(ask(None).values()) == {0.0}
