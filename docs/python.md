# Use from Python

<!-- agent-hint
covers: the recognizer class, wave files, keyword search and grammar search
source: ovos_stt_plugin_pocketsphinx/recognizer.py, test/test_recognizer.py, test/test_recognizer_errors.py
generated: no
verify: python3 docs/check_examples.py
see: models.md
-->

The `PocketSphinxRecognizer` class has a keyword search and a grammar search.
The plugin and `mycroft.conf` do not give access to these two modes.

## Make a recognizer

The constructor takes three paths: the acoustic model folder, the language model file and the dictionary file.
`get_default_english_model()` returns the three paths of the [built-in model](models.md#built-in-english-model).

```python
from ovos_stt_plugin_pocketsphinx.recognizer import PocketSphinxRecognizer

recognizer = PocketSphinxRecognizer(*PocketSphinxRecognizer.get_default_english_model())
```

## Methods

| Method | Input |
| :--- | :--- |
| `recognize(audio_data, keyword_entries=None, grammar=None)` | A `speech_recognition.AudioData` object. |
| `recognize_wav(file_path, keyword_entries=None, grammar=None)` | The path of an audio file that `speech_recognition.AudioFile` reads. |

Each method returns the text. It raises `speech_recognition.UnknownValueError` when the decoder finds no words.
The recognizer converts the audio to 16 kHz, 16-bit samples before it decodes.

```python
print(recognizer.recognize_wav("command.wav"))
```

## Keyword search

Give `keyword_entries` as a list of `(keyword, sensitivity)` pairs. Each sensitivity is from 0 to 1.
Run this example in the folder that holds your clone.

```python
import speech_recognition as sr
from ovos_stt_plugin_pocketsphinx.recognizer import PocketSphinxRecognizer

recognizer = PocketSphinxRecognizer(*PocketSphinxRecognizer.get_default_english_model())
with open("ovos-stt-plugin-pocketsphinx/test/goforward.raw", "rb") as f:
    audio = sr.AudioData(f.read(), 16000, 2)
text = recognizer.recognize(audio, keyword_entries=[("forward", 1.0)])
print("forward" in text)
```

```text
True
```

The sensitivity sets the threshold of the search to `1e(100 * sensitivity - 110)`.
A sensitivity of 1.0 is the strictest value.
A low value makes the search accept more: at 0.1 it reports "aardvark" for the test recording, which says "go forward ten meters".

A sensitivity outside the range, or a keyword that is not a string, raises `AssertionError`.

## Grammar search

Give `grammar` as the path of a JSGF grammar file.

- The grammar name and its public rule have the same name as the file, without the extension.
- The recognizer writes a `.fsg` file next to the grammar file.
- When that `.fsg` file exists, a call that gives `grammar` raises `TypeError`. Delete the `.fsg` file before each such call.

A path that does not exist raises `ValueError`. No test covers a successful grammar search.

When you give `keyword_entries` and `grammar`, the recognizer uses only the keywords.

## One recognizer for each mode

A call without `keyword_entries` and `grammar` does not select the language model search again.
Use a separate recognizer for free-form recognition after a keyword search or a grammar search.

---

[← Prev](models.md) · [Home](index.md) · [Next →](prerelease-quirks.md)
