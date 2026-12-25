# Pre-release quirks

<!-- agent-hint
covers: behavior that differs from the last stable release
source: ovos_stt_plugin_pocketsphinx/recognizer.py, pyproject.toml, ovos_stt_plugin_pocketsphinx/version.py
generated: no
verify: python3 docs/check_examples.py
see: models.md
-->

Behavior changes since the last stable release, newest first. This file is
reset at each stable release.

## 0.2.2a1

- `recognize_wav` also reads files when ovos-plugin-manager replaces
  `speech_recognition.AudioFile` with its own class.

## 0.2.0a2

- The plugin uses the pocketsphinx 5 API: the decoder takes its paths as
  keyword arguments.
- Default English models come from the pocketsphinx package itself
  (`get_model_path()`), not from SpeechRecognition's bundled data.
- The package metadata is in `pyproject.toml` only.
- The package registers the `opm.stt`, `opm.stt.config` and
  `mycroft.plugin.stt.config` entry point groups. Release 0.1.1 registers only
  `mycroft.plugin.stt`.

---

[← Prev](python.md) · [Home](index.md)
