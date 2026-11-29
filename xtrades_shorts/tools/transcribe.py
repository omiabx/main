"""Transcribe VO MP3s with word timestamps (faster-whisper small.en)."""
import json, sys, os, subprocess
import numpy as np
from faster_whisper import WhisperModel
m = WhisperModel(os.environ.get('ASR_MODEL','small.en'), device='cpu', compute_type='int8')
for path in sys.argv[1:]:
    pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 's16le', '-ac', '1', '-ar', '16000', '-'], capture_output=True, check=True).stdout
    audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768.0
    # no initial prompt on purpose: we want to hear misreads, not hide them
    segs, info = m.transcribe(audio, word_timestamps=True, beam_size=5, vad_filter=False)
    words = [{"w": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3), "p": round(w.probability, 3)} for s in segs for w in s.words]
    out = os.path.splitext(path)[0] + '.asr.json'
    json.dump(words, open(out, 'w'), indent=0)
    print(f"### {os.path.basename(path)} ({len(words)} words)\n" + ' '.join(w['w'] for w in words) + "\n")
