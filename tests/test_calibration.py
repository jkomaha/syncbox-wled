"""Colour calibration maths and how the engine applies it."""
import pytest
from syncbox_wled.calibration import Calibration


def test_defaults_change_nothing():
    zones = [[12.5, 200.0, 255.0], [0.0, 0.0, 0.0]]
    assert Calibration().apply(zones) is zones


def test_balance_scales_each_channel():
    cal = Calibration(green=88, blue=70)
    assert cal.apply([(255, 255, 255)])[0] == pytest.approx((255, 224.4, 178.5))


def test_saturation_keeps_greys_and_stays_in_range():
    assert Calibration(saturation=200).apply([(90, 90, 90)])[0] == pytest.approx((90, 90, 90))
    assert Calibration(saturation=0).apply([(200, 40, 90)])[0] == pytest.approx([Calibration.luma((200, 40, 90))] * 3)
    vivid = Calibration(saturation=200).apply([(250, 60, 10)])[0]
    assert vivid[0] == 255 and vivid[2] == 0


def test_gamma_darkens_midtones_but_not_full_or_black():
    out = Calibration(gamma=2.0).apply([(255, 127.5, 0)])[0]
    assert out == pytest.approx((255, 63.75, 0))


def test_white_balance_is_the_same_at_any_gamma():
    for gamma in (0.5, 1.0, 3.0):
        assert Calibration(blue=70, gamma=gamma).apply([(255, 255, 255)])[0] == pytest.approx((255, 255, 178.5))
