# Noise VAD documentation

<!-- agent-hint
covers: the reading order of the documentation
source: ovos_vad_plugin_noise/__init__.py, ovos_vad_plugin_noise/silence.py
generated: no
verify: python3 docs/check_examples.py
see: README.md
-->

Noise VAD tells speech from silence by the energy of each audio chunk, with no model.

With the default settings, a chunk is speech when its energy is at least half of the reference energy. The reference is the largest chunk energy since the start or the last `reset()`.

For the install command and the `mycroft.conf` block, read the [README](../README.md#install).

| Page | What you get there |
|---|---|
| [How the plugin decides](detection.md) | The chunk energy, the two tests, `reset()`, limits and tuning |
| [Use from Python](python.md) | The factory, the class methods and speech trimming |
