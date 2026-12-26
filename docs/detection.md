# How the plugin decides

<!-- agent-hint
covers: chunk energy, the method values, the ratio test, the threshold test, reset, limits and tuning
source: ovos_vad_plugin_noise/silence.py, ovos_vad_plugin_noise/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: docs/python.md
-->

This page tells you how the plugin computes the energy of a chunk and which test it runs. It also tells you where the result is wrong.

## Chunk energy

The plugin reads each chunk as 16-bit PCM audio. It computes the energy in three steps:

1. It computes the RMS of the chunk.
2. It subtracts that RMS value from each sample.
3. It computes the RMS of the result. This number is the energy.

The energy is not the plain RMS. For a signal that is centred on zero, the energy is about 1.41 times the plain RMS. A chunk of digital zeros has an energy of 0. The sample rate does not change the result.

## Methods

The `method` key selects the test.

| `method` | Test that runs |
|---|---|
| `"ratio"` | ratio |
| `"threshold"` | threshold |
| `"all"` | ratio |

The value `"all"` does not run the threshold test, so `"all"` and `"ratio"` give the same results. The values are lowercase. Any other value, such as `"ALL"`, selects the ratio test with no error. An empty value selects `"all"`.

## Ratio test

The ratio test compares the chunk with a reference energy.

```mermaid
flowchart TD
    A[Chunk] --> B[Compute the energy]
    B --> C{max_energy set?}
    C -- yes --> D[Reference = max_energy]
    C -- no --> E[Reference = largest energy since the last reset, this chunk included]
    D --> F{Energy above 0?}
    E --> F
    F -- yes --> G[Ratio = reference / energy]
    F -- no --> H[Ratio = 0]
    G --> I{Ratio above max_current_ratio_threshold?}
    H --> I
    I -- yes --> J[Silence]
    I -- no --> K[Speech]
```

## Threshold test

The threshold test keeps no history. A chunk is silence when its energy is less than `energy_threshold`.

Without `energy_threshold`, each chunk is silence until a `reset()` sets a threshold. `reset()` sets the threshold to 0.3 × `max_energy`, and only when `max_energy` has a value. With neither key, each chunk is silence, and the listener finds no speech.

The `mycroft.conf` that `ovos-config` ships sets `energy_threshold` to `1000.0`.

## Reset

`reset()` clears the reference energy when `max_energy` has no value. A configured `max_energy` stays.

`ovos-dinkum-listener` calls `reset()` after each command. With `listener.vad_pre_wake_enabled`, it also calls `reset()` when it finds no wake word after speech and returns to the VAD stage.

The listener calls `is_silence()` to find the start and the end of a command. With `listener.vad_pre_wake_enabled`, a speech chunk also starts wake word detection.

## Limits

These limits apply to the ratio test with no `max_energy`:

- The first chunk after the start or after `reset()` is speech, with the default ratio of `2.0`.
- A steady background noise reads as speech until a sound with more than two times its energy arrives. Each chunk has about the same energy as the reference.
- One loud sound, such as a click, raises the reference. Speech with less than half of that energy then reads as silence until `reset()`.

A chunk of digital zeros reads as speech in the ratio test, with or without `max_energy`. A muted microphone that sends zeros gives this result.

## Tuning

- A larger `max_current_ratio_threshold` makes more chunks speech. A smaller value makes more chunks silence.
- With `max_energy` set, the cut is fixed. A chunk with an energy above 0 and below `max_energy / max_current_ratio_threshold` is silence.
- With `"method": "threshold"` and an `energy_threshold`, the cut is also fixed. A chunk of digital zeros is silence when the threshold is above 0.

The correct values depend on your microphone and your room.

---

[Home](index.md) · [Next →](python.md)
