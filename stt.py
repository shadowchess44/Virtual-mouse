"""Speech-to-text (STT) helper for Virtual Mouse.

Uses faster-whisper for transcription and sounddevice for microphone capture.
Both are optional: if they are not installed the STT feature is disabled and the
rest of the app keeps working.

The module is safe to import anywhere; heavy imports happen lazily.
"""

import os
import threading
import warnings

# huggingface_hub uyarilari konsolu doldurmasin
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
warnings.filterwarnings("ignore", message=".*cache-system uses symlinks.*")
warnings.filterwarnings("ignore", message=".*sending unauthenticated requests.*")
warnings.filterwarnings("ignore", message=".*You are sending unauthenticated requests.*")

__all__ = [
    "available", "recording_available", "transcribe_available",
    "STTController",
]


def recording_available():
    try:
        import sounddevice  # noqa: F401
        return True
    except Exception:
        return False


def transcribe_available():
    try:
        import faster_whisper  # noqa: F401
        return True
    except Exception:
        return False


def available():
    return recording_available() and transcribe_available()


class STTController:
    """Toggle-based speech-to-text controller.

    Normal mode: an L-shaped gesture starts recording, the same gesture again
    stops recording, transcribes and types the result.
    Full mode (--full): the app keeps listening; the gesture only flips
    recording on/off. After each result it starts listening again.
    """

    def __init__(self, model_name="base", full_mode=False, type_fn=None,
                 status_fn=None):
        self.model_name = model_name
        self.full_mode = bool(full_mode)
        self.type_fn = type_fn
        self.status_fn = status_fn
        self.recording = False
        self._auto = False
        self._audio = []
        self._stream = None
        self._lock = threading.Lock()
        self._model = None
        self._model_lock = threading.Lock()

    def set_status(self, msg):
        if self.status_fn is not None:
            try:
                self.status_fn(msg)
            except Exception:
                pass

    def start_full(self):
        """Full mode: start listening right away, without a gesture."""
        if self.full_mode and not self.recording and not self._lock.locked():
            with self._lock:
                self._auto = True
                self._start()
                return "started"
        return "idle"

    def toggle(self):
        with self._lock:
            if self.recording:
                self._auto = False
                self._stop()
                return "stopped"
            else:
                self._auto = self.full_mode
                self._start()
                return "started"

    def _start(self):
        if not recording_available():
            self.set_status("mikrofon yok (sounddevice kurulu degil)")
            return
        self._audio = []
        try:
            import sounddevice as sd
            self._stream = sd.InputStream(samplerate=16000, channels=1, dtype="float32",
                                         callback=self._callback)
            self._stream.start()
            self.recording = True
            self.set_status("dinliyorum...")
        except Exception as e:
            self.set_status("mikrofon hatasi: %s" % e)
            self.recording = False

    def _callback(self, indata, frames, time_info, status):
        try:
            self._audio.append(indata.copy())
        except Exception:
            pass

    def _stop(self):
        self.recording = False
        if self._stream is not None:
            try:
                self._stream.stop()
                self._stream.close()
            except Exception:
                pass
            self._stream = None
        threading.Thread(target=self._transcribe_and_type, daemon=True).start()

    def _transcribe_and_type(self):
        try:
            self._work()
        finally:
            if self.full_mode and self._auto and not self.recording:
                self._start()

    def _work(self):
        if not transcribe_available():
            self.set_status("faster-whisper kurulu degil")
            return
        if not self._audio:
            self.set_status("ses kaydedilmedi")
            return
        try:
            import numpy as np
            audio = np.concatenate(self._audio, axis=0).flatten()
        except Exception as e:
            self.set_status("ses hatasi: %s" % e)
            return
        self.set_status("yaziya ceviriyorum...")
        try:
            text = self._transcribe(audio)
        except Exception as e:
            self.set_status("cevirme hatasi: %s" % e)
            return
        text = (text or "").strip()
        if not text:
            self.set_status("konusma duyulmadi")
            return
        self.set_status("yaziyorum...")
        if self.type_fn is not None:
            try:
                ok = self.type_fn(text)
            except Exception as e:
                self.set_status("yazma hatasi: %s" % e)
                return
            if ok is False:
                self.set_status("yazma hatasi: metin gonderilemedi")
                return
        self.set_status("bitti")

    def _transcribe(self, audio):
        with self._model_lock:
            if self._model is None:
                from faster_whisper import WhisperModel
                self._model = WhisperModel(self.model_name, device="cpu", compute_type="int8")
        segments, _info = self._model.transcribe(audio, language=None)
        return " ".join(s.text for s in segments).strip()

    def is_stt_gesture(self, features):
        try:
            f = features or {}
            thumb = f.get("thumb_open", f.get("thumb", False))
            index = f.get("index_open", f.get("index", False))
            middle = f.get("middle_open", f.get("middle", True))
            ring = f.get("ring_open", f.get("ring", True))
            pinky = f.get("pinky_open", f.get("pinky", True))
            return bool(thumb) and bool(index) and not middle and not ring and not pinky
        except Exception:
            return False
