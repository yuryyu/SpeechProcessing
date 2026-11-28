# A4 Speech Recognition with PocketSphinx

This folder contains examples of offline speech recognition and keyword spotting using
[PocketSphinx](https://github.com/cmusphinx/pocketsphinx) and its bundled US English model.

## Contents

- `audiofile.py`: Recognize speech from a WAV file
- `recognize.py`: Recognize speech from a WAV file with explicit model config and word timings
- `livespeech.py`: Continuous speech recognition from the microphone
- `keywordsearch.py`: Keyword spotting ("forward") from the microphone
- `Al_page_13_78_16k.wav`: Sample recording (16 kHz, mono, 16-bit) - "challenge each generals intelligence"

## Requirements

```
pip install pocketsphinx>=5.1.1 sounddevice
```

Or install everything from the repository root:

```
pip install -r requirements.txt
```

- The scripts are written for the **pocketsphinx 5.x** API. The US English acoustic model,
  language model and dictionary ship with the package, so no extra downloads are needed.
- Live scripts (`livespeech.py`, `keywordsearch.py`) need a microphone. PocketSphinx 5.x
  records through `sounddevice`.
- Input audio must be **16 kHz, mono, 16-bit PCM**, which is what the default model expects.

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

## Notes

- `audiofile.py` and `recognize.py` use the relative path `A4\Al_page_13_78_16k.wav`, so
  run them from the repository root.
- To use your own recording, convert it to 16 kHz mono first, e.g. in Praat or with
  `ffmpeg -i input.wav -ar 16000 -ac 1 output.wav`.
- With pocketsphinx 5.x the bundled model files are inside the `en-us/` subfolder of
  `get_model_path()`. Older tutorials written for 0.1.x use `get_model_path('en-us')`
  directly, which fails with `Failed to initialize PocketSphinx`.
- `keywordsearch.py` was checked by feeding the sample WAV through the same `LiveSpeech`
  code path: `challenge` was detected at both of its occurrences and `forward` (not in the
  recording) was never reported. The last word, `intelligence`, can be missed in live
  mode because the endpointer may end the utterance too soon.
