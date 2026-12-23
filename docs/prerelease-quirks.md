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

## 0.2.0a2

- The plugin uses the pocketsphinx 5 API: the decoder takes its paths as
  keyword arguments.
- Default English models come from the pocketsphinx package itself
  (`get_model_path()`), not from SpeechRecognition's bundled data.
- The package metadata is in `pyproject.toml` only.

---

[← Prev](python.md) · [Home](index.md)
