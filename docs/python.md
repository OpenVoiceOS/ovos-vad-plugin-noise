# Use from Python

<!-- agent-hint
covers: load the plugin in a script, the class methods, extract_speech and its keys
source: ovos_vad_plugin_noise/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/detection.md
-->

This page shows how to use the plugin in a script, with no listener.

## Load through the plugin manager

```python
from ovos_plugin_manager.vad import OVOSVADFactory

vad = OVOSVADFactory.create({"module": "ovos-vad-plugin-noise"})
```

The factory gives the plugin the `ovos-vad-plugin-noise` block of this dictionary. This dictionary has no block, so the plugin uses its own defaults. With no argument, `OVOSVADFactory.create()` reads the `listener.VAD` section of your configuration.

## Class and methods

The class is `ovos_vad_plugin_noise.NoiseVAD`.

| Call | Effect |
|---|---|
| `NoiseVAD(config=None, sample_rate=None)` | Takes the plugin block as `config`. It does not read the `listener.VAD` section. |
| `is_silence(chunk)` | Returns `True` for silence and `False` for speech. `chunk` is 16-bit PCM audio in `bytes`. |
| `reset()` | Clears the reference energy, as [Reset](detection.md#reset) tells. |
| `extract_speech(audio)` | Returns the first speech segment of `audio`, or `None`. It drops the audio after that segment. |

## Trim silence

`extract_speech()` comes from the `VADEngine` base class of [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager). It cuts the audio into frames and calls `is_silence()` for each frame. So it also changes the reference energy of the ratio test.

Speech starts when most frames in a window are speech. It ends when most frames in the window are silence. At that point the method returns the segment, with that last window in it. It returns `None` when the audio ends before that point.

These keys of the plugin block control it:

- `frame_duration_ms` (default `30`): the length of one frame.
- `padding_duration_ms` (default `300`): the length of the window.
- `thresh` (default `0.8`): the fraction of the window that "most" means. The count must be above it.

The frame length in bytes comes from `sample_rate`. Without this argument, the class reads `listener.sample_rate`, and uses `16000` when that key is absent.

With `listener.remove_silence`, `ovos-dinkum-listener` uses this method to trim a command longer than 1 second before a non-streaming STT plugin reads it. It keeps the full command when the method returns `None` or less than 1 second of audio.

---

[← Prev](detection.md) · [Home](index.md)
