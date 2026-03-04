"""
Beat Frequency Pattern

Simulates the stimulation pattern produced by the interference between two slightly
offset carrier frequencies (e.g. 600Hz and 609Hz produce a 9Hz beat). The
stimulation point oscillates between the neutral (N) electrode and the midpoint
of the left/right (L/R) electrodes at the beat frequency.

In alpha/beta space:
  N electrode    → (alpha=+1.0, beta=0)
  L/R midpoint   → (alpha=-0.5, beta=0)
  Full swing     → (alpha=-1.0, beta=0) — symmetric about centre
"""
import numpy as np
from qt_ui.patterns.threephase.base import ThreephasePattern, register_pattern


@register_pattern(category="basic")
class BeatFrequencyPattern(ThreephasePattern):
    display_name = "Beat Frequency"
    description = "Oscillates between the neutral and left/right electrodes, simulating carrier beat frequency interference"

    ACTIVE_DURATION = 2.0  # seconds of oscillation (including transitions)
    PAUSE_DURATION  = 2.0  # seconds held at alpha=-1
    TRANSITION      = 0.1  # seconds to ramp on/off

    def __init__(self, amplitude: float = 1.0, velocity: float = 9.0):
        super().__init__(amplitude=amplitude, velocity=velocity)
        self.time = 0.0        # oscillation phase accumulator
        self.cycle_time = 0.0  # wall-clock cycle timer (unscaled)

    def update(self, dt: float):
        self.cycle_time += dt
        cycle_phase = self.cycle_time % (self.ACTIVE_DURATION + self.PAUSE_DURATION)

        if cycle_phase < self.ACTIVE_DURATION:
            # Active phase: advance oscillation.
            self.time += dt * self.velocity
            osc = self.amplitude * np.sin(2.0 * np.pi * self.time)

            # Blend between oscillation and the pause value (-amplitude) at each end.
            if cycle_phase < self.TRANSITION:
                blend = cycle_phase / self.TRANSITION
            elif cycle_phase > self.ACTIVE_DURATION - self.TRANSITION:
                blend = (self.ACTIVE_DURATION - cycle_phase) / self.TRANSITION
            else:
                blend = 1.0

            alpha = blend * osc + (1.0 - blend) * (-self.amplitude)
        else:
            # Paused: hold at alpha=-1 (L/R side), oscillation timer frozen.
            alpha = -self.amplitude

        return alpha, 0.0
