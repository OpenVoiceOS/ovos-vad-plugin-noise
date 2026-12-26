# Noise VAD

<!-- agent-hint
covers: what the plugin does, install, the mycroft.conf block, config keys, one Python example
source: ovos_vad_plugin_noise/__init__.py, ovos_vad_plugin_noise/silence.py, pyproject.toml, test/test_e2e_listener.py
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) voice activity detection (VAD) plugin decides if an audio chunk is speech or silence. It uses the energy of the chunk, not its content, so it needs no machine learning model. In the `mycroft.conf` that `ovos-config` ships, it is the last step of the VAD fallback chain.

With the default method, a steady background noise reads as speech until a sound with more than two times its energy arrives. Read [How the plugin decides](docs/detection.md) before you select this plugin.

## Install

```bash
uv pip install --prerelease=allow ovos-vad-plugin-noise
```

Run this command in the Python environment of your listener. Then restart the listener.

The release 0.1.2 requires `ovos-plugin-manager` below 2.0.0. The `--prerelease=allow` flag selects a release that requires `ovos-plugin-manager` 2.1.0 or later.

## Configuration

Set the plugin as the VAD module in `mycroft.conf`.

```json
{
  "listener": {
    "VAD": {
      "module": "ovos-vad-plugin-noise",
      "ovos-vad-plugin-noise": {
        "method": "all",
        "max_current_ratio_threshold": 2.0
      }
    }
  }
}
```

The plugin reads these keys from its own block. The default is the value that the plugin code uses when the key is absent.

| Key | Default | Effect |
|---|---|---|
| `method` | `"all"` | The test that finds silence: `"ratio"`, `"threshold"` or `"all"`. The value `"all"` runs the ratio test only. |
| `max_current_ratio_threshold` | `2.0` | Ratio test: a chunk is silence when the reference energy divided by the chunk energy is larger than this value. |
| `energy_threshold` | none | Threshold test: a chunk is silence when its energy is less than this value. The ratio test ignores this key. |
| `max_energy` | none | The reference energy of the ratio test. Without it, the reference is the largest chunk energy since the start or the last `reset()`. |

The `mycroft.conf` that `ovos-config` ships sets `method` to `"all"`, `max_current_ratio_threshold` to `2.0` and `energy_threshold` to `1000.0` for this plugin. Your own configuration overrides these values.

With `"method": "threshold"`, give `energy_threshold` a value. With no `energy_threshold` and no `max_energy`, the plugin reports each chunk as silence.

The plugin does not read the `silence_method` key of `listener.VAD`.

## Example

Run this code from a clone of the repository. The two results are the ones that `test/test_e2e_listener.py` asserts.

```python
import wave

from ovos_vad_plugin_noise import NoiseVAD

vad = NoiseVAD(config={"method": "threshold", "energy_threshold": 200})

with wave.open("test/fixtures/command.wav", "rb") as wav:
    frames = wav.readframes(wav.getnframes())

print(vad.is_silence(b"\x00" * 960))              # True
print(vad.is_silence(frames[18 * 960:19 * 960]))  # False
```

## Documentation

| Page | What you get there |
|---|---|
| [How the plugin decides](docs/detection.md) | The chunk energy, the two tests, `reset()`, limits and tuning |
| [Use from Python](docs/python.md) | The factory, the class methods and speech trimming |
| [VAD plugins, OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/vad-plugins/) | The role of VAD in the listener and the other VAD plugins |

## Credits

The energy detector in `ovos_vad_plugin_noise/silence.py` comes from [ovos-listener](https://github.com/OpenVoiceOS/ovos-listener/blob/dev/ovos_listener/silence.py). The header of the file gives the copyright to Mycroft AI Inc. A comment in the file thanks the [speech_recognition](https://github.com/Uberi/speech_recognition) library for the energy computation.

## License

[Apache License 2.0](LICENSE)
