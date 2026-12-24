"""Decisions of each method on square waves, whose RMS energy is their amplitude."""
import struct

import pytest

from ovos_vad_plugin_noise import NoiseVAD


def _tone(amplitude, samples=480):
    return struct.pack("<2h", amplitude, -amplitude) * (samples // 2)


SILENCE = _tone(0)


@pytest.mark.parametrize("method", ["all", "ratio", "threshold"])
def test_digital_silence_is_silence(method):
    vad = NoiseVAD({"method": method})
    assert vad.is_silence(SILENCE) is True
    assert vad.is_silence(_tone(10000)) is False
    assert vad.is_silence(SILENCE) is True


@pytest.mark.parametrize("amplitude,silence", [
    (9000, False),  # ratio 1.1: speech for the ratio
    (4000, False),  # ratio 2.5: silence for the ratio, but above 1000
    (500, True),    # ratio 20 and below 1000
])
def test_all_uses_the_ratio_and_the_configured_threshold(amplitude, silence):
    vad = NoiseVAD({"method": "all", "energy_threshold": 1000})
    vad.is_silence(_tone(10000))
    assert vad.is_silence(_tone(amplitude)) is silence


def test_all_without_a_threshold_uses_the_ratio_after_a_reset():
    vad = NoiseVAD({})
    vad.is_silence(_tone(10000))
    vad.reset()
    vad.is_silence(_tone(10000))
    assert vad.is_silence(_tone(4000)) is True


def test_threshold_is_set_from_the_audio_when_it_is_not_configured():
    vad = NoiseVAD({"method": "threshold"})
    assert vad.is_silence(_tone(10000)) is False
    assert vad.is_silence(_tone(4000)) is False
    assert vad.is_silence(_tone(2000)) is True
    vad.reset()
    assert vad.is_silence(_tone(4000)) is False
    assert vad.is_silence(_tone(2000)) is True
