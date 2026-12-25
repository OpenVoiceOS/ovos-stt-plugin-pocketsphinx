# Agent notes

This repository is an OpenVoiceOS speech-to-text plugin that runs CMU PocketSphinx on the device.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_stt_plugin_pocketsphinx/__init__.py` | `PocketSphinxSTTPlugin`: configuration keys, English fallback, `PocketSphinxSTTConfig` |
| `ovos_stt_plugin_pocketsphinx/recognizer.py` | `PocketSphinxRecognizer`: path checks, keyword, grammar and free-form search, wave reader |
| `ovos_stt_plugin_pocketsphinx/version.py` | The version block that the release workflows edit |
| `pyproject.toml` | Metadata, dependencies, entry points. It names `readme.md` |
| `test/` | Tests and the recording `goforward.raw` |
| `docs/` | Documentation. `docs/check_examples.py` compares it with the source |
| `Dockerfile` | Server image, built by `.github/workflows/publish_docker.yml` |

## Setup and test

```bash
uv venv
uv pip install --python .venv/bin/python -e . pytest
.venv/bin/pytest test -v
```

`.github/workflows/build-tests.yml` builds the package and runs `pytest test -v`.
`test/license_tests.py` does not match the pytest file pattern, so that command does not run it.

`.github/workflows/lint.yml` runs ruff:

```bash
uvx ruff check . --exclude _gh_automations
```

Documentation check:

```bash
python3 docs/check_examples.py
```

## Rules that tests or workflows enforce

- `test/test_plugin.py` asserts that the plugin transcribes `goforward.raw` as `go forward ten meters`.
- `test/test_recognizer.py` and `test/test_recognizer_errors.py` assert the full text of the path and grammar errors.
- The same two files assert keyword search results at set sensitivities, and the range check of the sensitivity.
- `test/test_recognize_wav_source.py` asserts that `read_wave_file` works with both kinds of `AudioFile` class.
- `.github/workflows/license_check.yml` checks the licenses of the dependencies.
- A merged pull request to `dev` runs `.github/workflows/release_workflow.yml`. It edits `version.py` and `CHANGELOG.md`, except when the pull request changes only documentation. `docs/check_examples.py` does not count as documentation. Do not edit the two files by hand.
