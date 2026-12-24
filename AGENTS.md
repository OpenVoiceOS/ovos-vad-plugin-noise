# ovos-vad-plugin-noise

An OpenVoiceOS VAD plugin with no model. It finds silence from the energy of each audio chunk.

## Map

| Path | What it holds |
|---|---|
| `ovos_vad_plugin_noise/__init__.py` | `NoiseVAD`: reads the config keys and calls the detector |
| `ovos_vad_plugin_noise/silence.py` | `SilenceDetector`, `SilenceMethod`, the energy computation |
| `ovos_vad_plugin_noise/version.py` | Version block that the release workflows change |
| `pyproject.toml` | Metadata, dependencies, the `opm.VAD` entry point |
| `test/test_e2e_listener.py` | Tests of the plugin, alone and in the ovoscope listener harness |
| `test/fixtures/command.wav` | Audio that the tests read |
| `docs/` | `index.md`, `detection.md`, `python.md`, `check_examples.py` |

## Test

`.github/workflows/build_tests.yml` runs on a pull request to `dev`. It calls the shared `build-tests.yml` of `gh-automations`. That workflow builds the package, installs the wheel with the `test` extra, and runs `pytest test -v` with prereleases allowed.

To run the tests in the clone:

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/pytest test -v
```

`.github/workflows/license_check.yml` checks the licenses of the dependencies. The repository has no lint workflow.

After a change to the code or to the docs, run `python3 docs/check_examples.py`. No workflow runs it.

## Rules that the tests enforce

- The threshold method reports silence for a chunk of zeros.
- The threshold method with `energy_threshold` 200 reports speech for chunk 18 of the fixture.
- The fixture, played through the listener harness, gives `recognizer_loop:utterance`.

The tests do not cover the `ratio` method or the `all` method.

## Facts for a change

- `silence.py` imports `audioop`, which the standard library does not have from Python 3.13. `pyproject.toml` does not declare the replacement, `audioop-lts`. On Python 3.13 or later the package relies on `ovos-plugin-manager` to install it. The release 2.1.0 of that package does not declare it.
- The release workflows change `version.py` and `CHANGELOG.md`. Do not edit these files.
