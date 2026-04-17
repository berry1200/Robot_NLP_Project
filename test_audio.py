from core.perception.audio_pipeline import AudioPipeline  # test file for audio pipeline only

audio = AudioPipeline()

while True:
    text = audio.listen_and_transcribe()
    print("You said:", text)
