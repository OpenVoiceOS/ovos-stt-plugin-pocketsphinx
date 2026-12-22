"""recognize_wav reads a wave through whichever source class is installed.

ovos-plugin-manager 2.x replaced ``speech_recognition.AudioFile`` with its
own class (``ovos_plugin_manager.utils.audio``), which does not subclass
``speech_recognition.AudioSource``, exactly what ``Recognizer.record()``
asserts, so the old ``with sr.AudioFile(path) as source: r.record(source)``
raised ``AssertionError: Source must be an audio source``. Current OPM
releases ship that class without replacing ``sr.AudioFile`` (measured on
3.2.5a1), but this package declares ``ovos-plugin-manager>=1.0.0`` with
no upper bound, so both source classes are in range and these tests drive
the property ``record()`` checks rather than a version. Same shape as
ovos-microphone-plugin-files#26.
"""
import os
import shutil
import struct
import tempfile
import unittest
import wave
from unittest.mock import patch

import speech_recognition as sr

from ovos_stt_plugin_pocketsphinx.recognizer import PocketSphinxRecognizer


def _wave_file(test, frames=8000):
    folder = tempfile.mkdtemp(prefix="t4183-")
    test.addCleanup(shutil.rmtree, folder)
    path = os.path.join(folder, "a.wav")
    with wave.open(path, "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(16000)
        handle.writeframes(struct.pack(f"<{frames}h", *([0] * frames)))
    return path


class _OPMStyleSource:
    """Reads itself, as ovos-plugin-manager's class does.

    Deliberately NOT an ``sr.AudioSource`` and with no attribute
    ``record()`` needs, so a test that took the wrong branch would fail
    rather than quietly pass.
    """

    def __init__(self, path):
        self.path = path

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def read(self):
        with wave.open(self.path, "rb") as handle:
            raw = handle.readframes(handle.getnframes())
        return sr.AudioData(raw, 16000, 2)


class _UpstreamStyleSource(sr.AudioSource):
    """An ``AudioSource`` with no ``read()``, as the upstream class is."""

    def __init__(self, path):
        self.path = path
        self._file = None
        self.stream = None
        self.CHUNK = 4096
        self.SAMPLE_RATE = 16000
        self.SAMPLE_WIDTH = 2

    def __enter__(self):
        self._file = wave.open(self.path, "rb")
        self.stream = _WaveStream(self._file)
        return self

    def __exit__(self, *exc):
        self._file.close()
        return False


class _WaveStream:
    def __init__(self, handle):
        self.handle = handle

    def read(self, size):
        return self.handle.readframes(size // 2)


class TestReadWaveFile(unittest.TestCase):

    def test_an_opm_style_source_is_read_through_read(self):
        """The branch that was broken. record() refuses this source."""
        path = _wave_file(self)
        with patch.object(sr, "AudioFile", _OPMStyleSource):
            audio = PocketSphinxRecognizer.read_wave_file(path)
        self.assertIsInstance(audio, sr.AudioData)
        self.assertEqual(len(audio.frame_data), 16000)

    def test_an_upstream_source_is_read_through_record(self):
        """The branch that always worked, kept working."""
        path = _wave_file(self)
        with patch.object(sr, "AudioFile", _UpstreamStyleSource):
            audio = PocketSphinxRecognizer.read_wave_file(path)
        self.assertIsInstance(audio, sr.AudioData)
        self.assertEqual(len(audio.frame_data), 16000)

    def test_the_real_installed_source_is_read(self):
        """No patching. Whichever class this install actually has, the
        wave comes back. This is the test that would have caught the
        defect on a normal developer machine."""
        path = _wave_file(self)
        audio = PocketSphinxRecognizer.read_wave_file(path)
        self.assertIsInstance(audio, sr.AudioData)
        self.assertEqual(len(audio.frame_data), 16000)

    def test_the_no_patch_branch_matches_the_installed_class(self):
        """The control on the no-patch test above.

        OPM 2.x replaced ``sr.AudioFile`` with a non-``AudioSource``
        class; current OPM leaves the upstream class in place. Both
        shapes are inside the declared floor, so this control spies on
        both calls and asserts the branch matching the installed class
        is the one taken. An upstream change stays visible instead of
        silently switching which branch the no-patch test covers.
        """
        path = _wave_file(self)
        calls = []
        real_record = sr.Recognizer.record
        real_read = getattr(sr.AudioFile, "read", None)

        def record_spy(recognizer, source):
            calls.append("record")
            return real_record(recognizer, source)

        def read_spy(source):
            calls.append("read")
            return real_read(source)

        with patch.object(sr.Recognizer, "record", record_spy), \
                patch.object(sr.AudioFile, "read", read_spy, create=True):
            audio = PocketSphinxRecognizer.read_wave_file(path)

        self.assertIsInstance(audio, sr.AudioData)
        expected = "record" if issubclass(sr.AudioFile, sr.AudioSource) else "read"
        self.assertEqual(
            calls, [expected],
            f"installed sr.AudioFile is {sr.AudioFile!r}; read_wave_file "
            f"must take the {expected!r} branch for it")


if __name__ == "__main__":
    unittest.main()
