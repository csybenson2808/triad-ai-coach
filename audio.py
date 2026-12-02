"""Local speech recognition and macOS speech synthesis."""
import os
import io
import wave
import base64
import tempfile
import subprocess
import threading
import numpy as np
from faster_whisper import WhisperModel

lock = threading.Lock()
whisper = None

def transcribe(raw):
    global whisper
    with wave.open(io.BytesIO(raw), 'rb') as f:
        if f.getnchannels() != 1 or f.getsampwidth() != 2 or f.getframerate() != 16000:
            raise ValueError('Expected mono 16 kHz PCM audio')
        samples = np.frombuffer(f.readframes(f.getnframes()), dtype='<i2').astype(np.float32) / 32768
    with lock:
        if whisper is None:
            whisper = WhisperModel('base.en', device='cpu', compute_type='int8')
        segments, _ = whisper.transcribe(samples, language='en', vad_filter=True)
        return ' '.join((s.text.strip() for s in segments)).strip()


def speak(text):
    with tempfile.TemporaryDirectory() as d:
        a, b = (os.path.join(d, 'speech.aiff'), os.path.join(d, 'speech.wav'))
        subprocess.run(['say', '-o', a, '-f', '-'], input=text, text=True, check=True, timeout=90)
        subprocess.run(['afconvert', '-f', 'WAVE', '-d', 'LEI16', a, b], check=True, timeout=30)
        with open(b, 'rb') as f:
            return base64.b64encode(f.read()).decode()
