try:
    import truststore  # use the OS certificate store (needed behind TLS-inspecting proxies)

    truststore.inject_into_ssl()
except ImportError:
    pass

from dotenv import load_dotenv

load_dotenv()

from deepgram import DeepgramClient

client = DeepgramClient()

with open("A4/Al_page_13_78_16k.wav", "rb") as audio_file:
    response = client.listen.v1.media.transcribe_file(
        request=audio_file.read(),
        model="nova-3",
        language="en",
    )
    print(response.results.channels[0].alternatives[0].transcript)