# Models

<!-- agent-hint
covers: the built-in English model, custom models, fallback rules and errors
source: ovos_stt_plugin_pocketsphinx/__init__.py, ovos_stt_plugin_pocketsphinx/recognizer.py
generated: no
verify: python3 docs/check_examples.py
see: python.md
-->

This page tells which model the plugin loads, how to use your own model, and what the errors mean.

## When the model loads

The plugin reads its configuration and its language one time, when OpenVoiceOS loads it.
The `language` argument of a transcription request has no effect.
To change the language or a model, change `mycroft.conf` and restart OpenVoiceOS.

The plugin does not download models.

## Built-in English model

The `pocketsphinx` package ships a US English model. The plugin finds it with `get_model_path()`.
These paths are relative to that folder.

| Key | Built-in path |
| :--- | :--- |
| `acoustic-model` | `en-us/en-us` |
| `language-model` | `en-us/en-us.lm.bin` |
| `pronounciation-dictionary` | `en-us/cmudict-en-us.dict` |

A language tag that starts with `en` uses this model, so `en-GB` gets the US English model too.

The plugin checks each of the three keys separately. It uses the built-in path when a key is not set, or when its path does not exist.
The plugin gives no error for a wrong English path. It only writes one of these info messages to the log.

| Key | Log message |
| :--- | :--- |
| `pronounciation-dictionary` | `Falling back to default english dictionary` |
| `language-model` | `Falling back to default english language model` |
| `acoustic-model` | `Falling back to default english acoustic model` |

## Other languages

For a language other than English, set all three keys. There is no default.
The plugin does not load when one key is missing.

Use absolute paths. The plugin does not expand `~`.

You can find models in these places.

- [Iberian language models](https://github.com/JarbasIberianLanguageResources/iberian-sphinx)
- [CMU Sphinx acoustic and language models on SourceForge](https://sourceforge.net/projects/cmusphinx/files/Acoustic%20and%20Language%20Models/)

The plugin lists only `en-us` in the STT configurations that it gives to OpenVoiceOS.

## Errors for a wrong path

This applies to languages other than English. The plugin raises `speech_recognition.RequestError` with one of these messages.
The path is at the end of each message.

| Checked | Message starts with |
| :--- | :--- |
| Folder of `acoustic-model` | `missing PocketSphinx language model parameters directory:` |
| File of `language-model` | `missing PocketSphinx language model file:` |
| File of `pronounciation-dictionary` | `missing PocketSphinx phoneme dictionary file:` |

The plugin checks the paths in the order of the table, and it reports the first wrong one.

## Entry points

The package registers the name `ovos-stt-plugin-pocketsphinx` in these entry point groups.

| Group | Object |
| :--- | :--- |
| `opm.stt` | `ovos_stt_plugin_pocketsphinx:PocketSphinxSTTPlugin` |
| `opm.stt.config` | `ovos_stt_plugin_pocketsphinx:PocketSphinxSTTConfig` |
| `mycroft.plugin.stt` | `ovos_stt_plugin_pocketsphinx:PocketSphinxSTTPlugin` |
| `mycroft.plugin.stt.config` | `ovos_stt_plugin_pocketsphinx:PocketSphinxSTTConfig` |

---

[Home](index.md) · [Next →](python.md)
