"""
Circuit settings of Factorio 2.1. The values the game assumes for a key that is
left out of a blueprint were read from blueprints made by the game itself.
"""

import copy

import pytest

from draftsman.entity import (
    Boiler,
    CargoLandingPad,
    Lab,
    LandMine,
    SelectorCombinator,
    SpacePlatformHub,
)

VERSION = (2, 1)
# Draftsman leaves out the wire that is on; the game takes it as on
RED = {"green": False}


@pytest.mark.parametrize(
    ("cls", "settings"),
    [
        (CargoLandingPad, {"set_requests": True, "read_contents": False}),
        (CargoLandingPad, {"input_networks": RED, "output_networks": RED}),
        (Boiler, {"read_fuel": True, "input_networks": RED, "output_networks": RED}),
        (Lab, {"read_fuel": True, "input_networks": RED, "output_networks": RED}),
        (LandMine, {"input_networks": RED}),
    ],
)
def test_setting_survives_a_round_trip(cls, settings):
    original = {"name": cls().name, "position": {"x": 0.5, "y": 0.5}}
    # Copied: a decoded blueprint never holds the same object in two places
    original["control_behavior"] = {k: copy.copy(v) for k, v in settings.items()}

    entity = cls.from_dict(original, version=VERSION)

    assert entity.to_dict(version=VERSION)["control_behavior"] == settings


@pytest.mark.parametrize("signal", ["signal-T", "signal-D", "signal-L"])
def test_time_signal_the_game_would_not_restore_is_written(signal):
    key = {"signal-T": "game_tick", "signal-D": "day_tick", "signal-L": "day_length"}
    combinator = SelectorCombinator(operation="time")
    setattr(combinator, key[signal] + "_signal", signal)

    behavior = combinator.to_dict(version=VERSION)["control_behavior"]

    assert behavior[key[signal] + "_signal"] == {"name": signal, "type": "virtual"}


def test_time_signals_left_out_stay_out():
    combinator = SelectorCombinator(operation="time")

    assert combinator.game_tick_signal is None
    assert (
        "game_tick_signal"
        not in combinator.to_dict(version=VERSION)["control_behavior"]
    )


def test_requesting_construction_materials_is_written():
    hub = SpacePlatformHub(request_missing_construction_materials=True)

    assert hub.to_dict(version=VERSION)["request_missing_construction_materials"]
    assert SpacePlatformHub().request_missing_construction_materials is False
