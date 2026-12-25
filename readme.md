# PocketSphinx STT plugin

<!-- agent-hint
covers: what the plugin is, how to install and configure it, one Python example
source: ovos_stt_plugin_pocketsphinx/__init__.py, ovos_stt_plugin_pocketsphinx/recognizer.py, pyproject.toml, test/test_plugin.py
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) speech-to-text (STT) plugin runs [CMU PocketSphinx](https://cmusphinx.github.io/) on your device.
The accuracy is very low, and the plugin is not recommended.
It comes from an old [mycroft-core pull request](https://github.com/MycroftAI/mycroft-core/pull/1184).

## Install

The release on PyPI is 0.1.1. These pages describe code that 0.1.1 does not contain, so install from a clone.

```bash
git clone https://github.com/OpenVoiceOS/ovos-stt-plugin-pocketsphinx
uv pip install ./ovos-stt-plugin-pocketsphinx
```

Use the environment that runs OpenVoiceOS, then restart OpenVoiceOS.

## Configuration

Set the plugin in `mycroft.conf`.

```json
{
  "stt": {
    "module": "ovos-stt-plugin-pocketsphinx"
  }
}
```

With an English language tag, this is enough. The plugin uses the US English model of the `pocketsphinx` package.

For another model, give the three paths.

```json
{
  "stt": {
    "module": "ovos-stt-plugin-pocketsphinx",
    "ovos-stt-plugin-pocketsphinx": {
      "acoustic-model": "/path/to/hmm_folder",
      "language-model": "/path/to/model.lm.bin",
      "pronounciation-dictionary": "/path/to/words.dict"
    }
  }
}
```

| Key | Default | Effect |
| :--- | :--- | :--- |
| `lang` | `stt.lang`, then the global `lang` | The language of the plugin. |
| `acoustic-model` | English: the built-in model. Other languages: none. | Folder of the acoustic model. |
| `language-model` | English: the built-in model. Other languages: none. | Language model file. |
| `pronounciation-dictionary` | English: the built-in dictionary. Other languages: none. | Pronunciation dictionary file. |

Write `pronounciation-dictionary` with this spelling. [Models](docs/models.md) tells what happens when a path is wrong.

## Example

This example transcribes the test recording of the repository. Run it in the folder that holds your clone.

```python
import speech_recognition as sr
from ovos_stt_plugin_pocketsphinx import PocketSphinxSTTPlugin

plugin = PocketSphinxSTTPlugin(config={"lang": "en-us"})
with open("ovos-stt-plugin-pocketsphinx/test/goforward.raw", "rb") as f:
    audio = sr.AudioData(f.read(), 16000, 2)
print(plugin.execute(audio))
```

```text
go forward ten meters
```

`execute` raises `speech_recognition.UnknownValueError` when the decoder finds no words.

## HTTP server

To serve the plugin over HTTP, install [ovos-stt-http-server](https://github.com/OpenVoiceOS/ovos-stt-http-server). Then run this command.

```bash
ovos-stt-server --engine ovos-stt-plugin-pocketsphinx
```

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Documentation index](docs/index.md) | All the pages of this repository. |
| [Models](docs/models.md) | The built-in model, your own models, and the errors. |
| [Use from Python](docs/python.md) | Wave files, keyword search and grammar search. |
| [STT plugins, OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/stt-plugins/) | The other STT plugins and how to select one. |

## License

[Apache 2.0](LICENSE)
