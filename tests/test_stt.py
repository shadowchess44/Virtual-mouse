Speech-to-text (STT) tests. Run: python -m unittest tests.test_stt

No real microphone or whisper model is used: sounddevice and faster_whisper are
stubbed, so these tests run anywhere.
