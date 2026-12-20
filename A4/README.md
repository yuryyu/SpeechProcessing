# A4 Speech Recognition and Synthesis

This folder contains examples of speech recognition, keyword spotting and text-to-speech:

- **Offline** with [PocketSphinx](https://github.com/cmusphinx/pocketsphinx) and its bundled
  US English model. No internet or account needed.
- **Cloud** with [Deepgram](https://deepgram.com/): the Nova-3 speech-to-text model and Aura-2
  text-to-speech. Needs internet and a Deepgram API key.

## Contents

| File | Engine | What it does |
|------|--------|--------------|
| `audiofile.py` | PocketSphinx | Recognize speech from a WAV file |
| `recognize.py` | PocketSphinx | Recognize speech from a WAV file with explicit model config and word timings |
| `livespeech.py` | PocketSphinx | Continuous speech recognition from the microphone |
| `keywordsearch.py` | PocketSphinx | Keyword spotting ("forward") from the microphone |
| `deepgram_wav_transcript.py` | Deepgram | Transcribe the sample WAV file (pre-recorded audio) |
| `deepgram_live.py` | Deepgram | Live microphone transcription over a WebSocket |
| `deepgram_tts.py` | Deepgram | Text-to-speech, saves the result to `output.mp3` |
| `Al_page_13_78_16k.wav` | - | Sample recording (16 kHz, mono, 16-bit): "challenge each generals intelligence" |
| `requirements.txt` | - | Python packages needed by the scripts in this folder |

## Requirements

Install the packages for this folder:

```
pip install -r A4/requirements.txt
```

| Package | Used by | Purpose |
|---------|---------|---------|
| `pocketsphinx>=5.1.1` | PocketSphinx scripts | Offline recognizer with bundled US English model |
| `sounddevice` | `livespeech.py`, `keywordsearch.py`, `deepgram_live.py` | Microphone capture (PortAudio) |
| `deepgram-sdk>=7.24.0` | `deepgram_*.py` | Deepgram API client (REST + WebSocket) |
| `dotenv` | `deepgram_*.py` | Installs `python-dotenv`; loads `DEEPGRAM_API_KEY` from a `.env` file |
| `truststore` | `deepgram_*.py` | Makes Python trust the Windows/macOS certificate store (see [Corporate network](#corporate-network-ssl-errors)) |

- The PocketSphinx scripts are written for the **pocketsphinx 5.x** API. The model files ship
  with the package, so no extra downloads are needed.
- Live scripts need a microphone. List devices with `python A4/deepgram_live.py --list-devices`.
- PocketSphinx input audio must be **16 kHz, mono, 16-bit PCM**, which is what the default
  model expects.

### Deepgram API key

The Deepgram scripts read the key from the `DEEPGRAM_API_KEY` environment variable. Create a
free key at [console.deepgram.com](https://console.deepgram.com/), then do one of the following:

- Create a `.env` file in `A4/` or the repository root:
  ```
  DEEPGRAM_API_KEY=your_key_here
  ```
  `.env` is listed in `.gitignore`, so the key will not be committed.
- Or set it for the current shell:
  ```
  set DEEPGRAM_API_KEY=your_key_here          (cmd)
  $env:DEEPGRAM_API_KEY="your_key_here"       (PowerShell)
  export DEEPGRAM_API_KEY=your_key_here       (bash)
  ```

Without a key the scripts stop with `Set DEEPGRAM_API_KEY before recording.` or
`The client must be instantiated by either passing in api_key or setting DEEPGRAM_API_KEY`.

## Scripts

### audiofile.py
The simplest way to recognize speech in a file. `AudioFile` splits the recording into
speech segments and prints the hypothesis for each one.

```
python A4/audiofile.py
```
Output:
```
challenge each generals intelligence
```

### recognize.py
Same recognition as `audiofile.py`, but it builds the decoder config explicitly:

| Key       | Value                          | Meaning                    |
|-----------|--------------------------------|----------------------------|
| `hmm`     | `en-us/en-us`                  | Acoustic model folder      |
| `lm`      | `en-us/en-us.lm.bin`           | Language model (trigram)   |
| `dict`    | `en-us/cmudict-en-us.dict`     | Pronunciation dictionary   |
| `verbose` | `False`                        | Suppress decoder logging   |

For each recognized phrase it prints a table of words with start and end times. Times
come from frame indices divided by the frame rate of 100 frames/s.

```
python A4/recognize.py
```
Output:
```
challenge each generals intelligence
----------------------------
| start |  end  |   word   |
----------------------------
|  0.0s | 0.02s |      <s> |
| 0.03s | 0.44s | challenge |
| 0.45s | 0.84s |     each |
| 0.85s | 1.28s | generals(2) |
| 1.29s | 1.31s |    <sil> |
| 1.32s | 2.21s | intelligence |
| 2.22s | 2.29s |     </s> |
----------------------------
```
`<s>` and `</s>` mark the start and end of the utterance, `<sil>` is silence, and `(2)`
means the decoder used an alternative pronunciation from the dictionary.

### livespeech.py
Listens on the default microphone and prints each phrase after you stop speaking. An
endpointer (voice activity detection) splits the audio into utterances.

```
python A4/livespeech.py
```
Press `Ctrl+C` to stop.

### keywordsearch.py
Keyword spotting: instead of transcribing everything, the decoder listens only for the
keyphrase `forward` and reports each detection.

```
python A4/keywordsearch.py
```
Each detection prints a list of `(word, log probability, start frame, end frame)`.
The numbers below are illustrative:
```
Listening for 'forward' (Ctrl+C to stop)...
[('forward', <log prob>, <start frame>, <end frame>)]
```

Parameters:
- `keyphrase`: the word or phrase to spot. It must be in the pronunciation dictionary.
- `kws_threshold`: detection threshold. Lower values (e.g. `1e-30`) give more detections
  and more false alarms. Higher values (e.g. `1e-10`) give fewer of both. Tune it for your
  microphone and keyword; longer keyphrases usually need a lower threshold.

### deepgram_wav_transcript.py
Uploads `A4/Al_page_13_78_16k.wav` to the Deepgram pre-recorded API (`transcribe_file`)
with the `nova-3` model and prints the transcript.

```
python A4/deepgram_wav_transcript.py
```

### deepgram_live.py
Streams microphone audio (16-bit PCM, `linear16`) over a WebSocket to the Deepgram live API
and prints each final transcript as you speak. It uses `nova-3` with `smart_format`
(punctuation and capitalization). A capture thread puts audio into a queue and a sender
thread forwards it to Deepgram. If the sender falls behind, chunks are dropped and a warning
is printed at the end.

```
python A4/deepgram_live.py --list-devices      # show microphones and their IDs
python A4/deepgram_live.py                     # record from the default microphone
python A4/deepgram_live.py --device 1 --language en
```

| Option | Default | Meaning |
|--------|---------|---------|
| `--list-devices` | - | Print audio devices and exit (no API key needed) |
| `--device` | system default | Input device name or numeric ID |
| `--sample-rate` | `16000` | Sample rate in Hz, also sent to Deepgram |
| `--channels` | `1` | Number of input channels |
| `--block-duration` | `0.1` | Audio block length in seconds |
| `--language` | `en` | Recognition language code |

Press `Ctrl+C` to stop. The script then sends any remaining audio for finalization and
closes the stream.

### deepgram_tts.py
Converts a fixed sentence to speech with the `aura-2-asteria-en` voice. The audio arrives
as a stream of chunks, which the script writes to `output.mp3` in the current directory.

```
python A4/deepgram_tts.py
```
Output:
```
Sending text-to-speech request...
Audio saved to output.mp3 (<n> chunks received)
```
Edit the `text=` and `model=` arguments to change the sentence or the voice. If the request
fails (for example because of an invalid key), an empty `output.mp3` may be left behind.

## Corporate network (SSL errors)

Behind a TLS-inspecting proxy, Deepgram calls fail with:
```
httpx.ConnectError: [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: self signed certificate in certificate chain
```
The SDK uses its own CA bundle (`certifi`), which does not include the proxy's root
certificate. Each Deepgram script therefore starts with:
```python
try:
    import truststore
    truststore.inject_into_ssl()
except ImportError:
    pass
```
This makes Python use the operating system certificate store, which already trusts the
corporate certificate. It applies to both the HTTPS (file transcription, TTS) and WebSocket
(live) connections. If `truststore` is not installed, the scripts still run, using the
default CA bundle.

If `pip install` itself fails with the same SSL error, install from an index your network
trusts, e.g. the internal devpi:
```
pip install --trusted-host devpi.qualcomm.com -i https://devpi.qualcomm.com/qcom/rel -r A4/requirements.txt
```

## Notes

- `audiofile.py`, `recognize.py` and `deepgram_wav_transcript.py` use the relative path
  `A4/Al_page_13_78_16k.wav`, so run them from the repository root.
- To use your own recording, convert it to 16 kHz mono first, e.g. in Praat or with
  `ffmpeg -i input.wav -ar 16000 -ac 1 output.wav`.
- With pocketsphinx 5.x the bundled model files are inside the `en-us/` subfolder of
  `get_model_path()`. Older tutorials written for 0.1.x use `get_model_path('en-us')`
  directly, which fails with `Failed to initialize PocketSphinx`.
- `keywordsearch.py` was checked by feeding the sample WAV through the same `LiveSpeech`
  code path: `challenge` was detected at both of its occurrences and `forward` (not in the
  recording) was never reported. The last word, `intelligence`, can be missed in live
  mode because the endpointer may end the utterance too soon.
- The Deepgram scripts were checked with an invalid test key. All three reached the Deepgram
  API (HTTPS and WebSocket) and got the expected `401 Invalid credentials` response, and the
  key was also picked up correctly from `A4/.env`. A full run with a valid key, producing a
  transcript and audio, has not been done yet.
