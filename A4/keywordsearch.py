from pocketsphinx import LiveSpeech

speech = LiveSpeech(keyphrase='forward', kws_threshold=1e-20)
print("Listening for 'forward' (Ctrl+C to stop)...")
for phrase in speech:
    print(phrase.segments(detailed=True))
