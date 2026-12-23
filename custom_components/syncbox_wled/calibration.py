"""Per-output colour calibration: saturation, gamma, then red/green/blue balance.

No Home Assistant imports here, so it can be unit-tested on its own.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class Calibration:
    """The defaults leave colours exactly as they came from the box."""

    red: float = 100.0  # %, balance only turns a channel down so nothing clips
    green: float = 100.0
    blue: float = 100.0
    saturation: float = 100.0  # %, 0 = greyscale, above 100 = more vivid
    gamma: float = 1.0  # above 1 = darker, richer midtones

    @property
    def neutral(self) -> bool:
        return self == Calibration()

    @staticmethod
    def luma(rgb) -> float:  # noqa: ANN001
        return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]

    def apply(self, zones):  # noqa: ANN001, ANN201
        """Calibrated copy of the zone colours (the same object when there is nothing to do)."""
        if self.neutral:
            return zones
        gains = (self.red / 100.0, self.green / 100.0, self.blue / 100.0)
        sat = self.saturation / 100.0
        out = []
        for rgb in zones:
            if sat != 1.0:
                grey = self.luma(rgb)
                rgb = [min(255.0, max(0.0, grey + (v - grey) * sat)) for v in rgb]
            if self.gamma != 1.0:
                rgb = [255.0 * (v / 255.0) ** self.gamma for v in rgb]
            # balance last, so white keeps its tint correction whatever the gamma
            out.append([v * g for v, g in zip(rgb, gains)])
        return out
