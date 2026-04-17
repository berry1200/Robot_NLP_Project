import sounddevice as sd
import numpy as np
import whisper
import librosa
from scipy.signal import butter, filtfilt


class AudioPipeline:
    """
    PRODUCTION AUDIO PIPELINE (Phase A5 + ASR Confidence)
    -----------------------------------------------------
    - Push-to-talk
    - Silence detection
    - Band-pass filtering (300–3400 Hz)
    - English-only Whisper
    - ASR confidence extraction
    """

    def __init__(self, device_index=9, silence_threshold=0.02):
        print("Loading Whisper model...")
        self.model = whisper.load_model("base")
        print("✅ Whisper loaded.")
        self.device_index = device_index
        self.silence_threshold = silence_threshold

    # -------------------------------------------------
    # BAND-PASS FILTER (Speech Isolation)
    # -------------------------------------------------
    def bandpass_filter(self, audio, sr, lowcut=300, highcut=3400, order=5):

        nyquist = 0.5 * sr
        low = lowcut / nyquist
        high = highcut / nyquist

        b, a = butter(order, [low, high], btype='band')
        filtered_audio = filtfilt(b, a, audio)

        return filtered_audio.astype(np.float32)

    # -------------------------------------------------
    # RECORD AUDIO (Push-to-Talk)
    # -------------------------------------------------
    def record_audio(self, duration=4):

        input("🔘 Press ENTER to start speaking...")

        devices = sd.query_devices()
        device_info = devices[self.device_index]
        sample_rate = int(device_info["default_samplerate"])

        print(f"🎤 Recording ({duration}s)... Speak clearly.")

        recording = sd.rec(
            int(duration * sample_rate),
            samplerate=sample_rate,
            channels=1,
            dtype="float32",
            device=self.device_index
        )

        sd.wait()
        print("Recording complete.")

        return recording.flatten(), sample_rate

    # -------------------------------------------------
    # SILENCE CHECK
    # -------------------------------------------------
    def is_silence(self, audio):
        energy = np.max(np.abs(audio))
        return energy < self.silence_threshold

    # -------------------------------------------------
    # TRANSCRIBE WITH CONFIDENCE
    # -------------------------------------------------
    def listen_and_transcribe(self):

        audio, sr = self.record_audio()

        if self.is_silence(audio):
            print("⚠ No speech detected.")
            return "", 0.0

        # Apply Band-Pass Filter
        audio = self.bandpass_filter(audio, sr)

        # Resample to 16000 Hz for Whisper
        if sr != 16000:
            audio = librosa.resample(audio, orig_sr=sr, target_sr=16000)
            sr = 16000

        print("🧠 Transcribing (English mode)...")

        result = self.model.transcribe(
            audio,
            fp16=False,
            language="en"
        )

        text = result["text"].strip()

        if len(text.split()) < 1:
            print("⚠ Speech unclear.")
            return "", 0.0

        # ---------------------------------------------
        # ASR CONFIDENCE ESTIMATION
        # ---------------------------------------------
        segments = result.get("segments", [])

        if segments:
            avg_logprob = np.mean([seg["avg_logprob"] for seg in segments])
            asr_confidence = float(np.exp(avg_logprob))  # convert log prob to probability
        else:
            asr_confidence = 0.0

        print(f"📝 Transcription: {text}")
        print(f"🎯 ASR Confidence: {round(asr_confidence, 4)}")

        return text, asr_confidence
