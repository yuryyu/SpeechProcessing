"""
Apply digital filters and FFT analysis to speech signals.

Loads a WAV file (default: A1/Al_page_13_78.wav), applies a filter, and plots
the original and filtered signals in time domain, as magnitude spectra (FFT)
and as spectrograms. Optionally saves and/or plays the filtered signal.

Supported filters:
    lowpass   - Butterworth low-pass   (--cutoff F)
    highpass  - Butterworth high-pass  (--cutoff F)
    bandpass  - Butterworth band-pass  (--band F_LOW F_HIGH)
    bandstop  - Butterworth band-stop  (--band F_LOW F_HIGH)
    preemph   - Pre-emphasis y[n] = x[n] - a*x[n-1]  (--alpha A)
    moving    - Moving-average FIR smoother  (--taps N)

Examples:
    python A3/speech_filter_fft.py
    python A3/speech_filter_fft.py --filter bandpass --band 300 3400
    python A3/speech_filter_fft.py --filter highpass --cutoff 1000 --save out.wav --play
    python A3/speech_filter_fft.py my.wav --filter preemph --alpha 0.97
"""

import argparse
import os
import sys
import platform

import numpy as np
import matplotlib.pyplot as plt
from scipy import signal

# Platform detection
PLATFORM = sys.platform
OS_NAME = platform.system()
print(f"Running on: {OS_NAME} ({PLATFORM})")

try:
    import soundfile as sf
except ImportError:
    print("Error: soundfile is required to read WAV files (pip install soundfile).")
    sys.exit(1)

try:
    import sounddevice as sd
except ImportError:
    print("Warning: sounddevice not available. Playback disabled.")
    sd = None

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_WAV = os.path.join(SCRIPT_DIR, '..', 'A1', 'Al_page_13_78.wav')


def load_wav(path):
    """Read a WAV file and return (mono float signal, sample rate)."""
    data, fs = sf.read(path, dtype='float64')
    if data.ndim > 1:
        data = data.mean(axis=1)  # mix down to mono
    return data, fs


def butter_filter(x, fs, btype, freqs, order=4):
    """Zero-phase Butterworth filter. freqs is a scalar or (low, high) in Hz."""
    sos = signal.butter(order, freqs, btype=btype, fs=fs, output='sos')
    return signal.sosfiltfilt(sos, x), sos


def preemphasis(x, alpha=0.97):
    """First-order high-frequency boost commonly used before speech analysis."""
    b, a = [1.0, -alpha], [1.0]
    return signal.lfilter(b, a, x), (b, a)


def moving_average(x, taps=5):
    """Simple FIR low-pass: average of the last `taps` samples."""
    b, a = np.ones(taps) / taps, [1.0]
    return signal.lfilter(b, a, x), (b, a)


def apply_filter(x, fs, args):
    """Dispatch to the selected filter. Returns (filtered signal, coeffs, label)."""
    if args.filter in ('lowpass', 'highpass'):
        y, coeffs = butter_filter(x, fs, args.filter, args.cutoff, args.order)
        label = f'{args.filter} {args.cutoff:g} Hz (order {args.order})'
    elif args.filter in ('bandpass', 'bandstop'):
        y, coeffs = butter_filter(x, fs, args.filter, args.band, args.order)
        label = f'{args.filter} {args.band[0]:g}-{args.band[1]:g} Hz (order {args.order})'
    elif args.filter == 'preemph':
        y, coeffs = preemphasis(x, args.alpha)
        label = f'pre-emphasis alpha={args.alpha:g}'
    elif args.filter == 'moving':
        y, coeffs = moving_average(x, args.taps)
        label = f'moving average {args.taps} taps'
    else:
        raise ValueError(f'Unknown filter: {args.filter}')
    return y, coeffs, label


def compute_fft(x, fs):
    """One-sided magnitude spectrum in dB, using a Hann window."""
    n = len(x)
    window = np.hanning(n)
    X = np.fft.rfft(x * window)
    freqs = np.fft.rfftfreq(n, d=1.0 / fs)
    mag = np.abs(X) * 2.0 / np.sum(window)  # amplitude-correct normalisation
    mag_db = 20 * np.log10(mag + 1e-12)
    return freqs, mag_db


def frequency_response(coeffs, fs):
    """Return (freqs, |H| in dB) for SOS or (b, a) coefficients."""
    if isinstance(coeffs, np.ndarray) and coeffs.ndim == 2:  # SOS
        w, h = signal.sosfreqz(coeffs, worN=4096, fs=fs)
    else:
        b, a = coeffs
        w, h = signal.freqz(b, a, worN=4096, fs=fs)
    return w, 20 * np.log10(np.abs(h) + 1e-12)


def plot_results(x, y, fs, coeffs, label, fmax):
    t = np.arange(len(x)) / fs
    f_x, X_db = compute_fft(x, fs)
    f_y, Y_db = compute_fft(y, fs)
    w, H_db = frequency_response(coeffs, fs)

    fig, ax = plt.subplots(3, 2, figsize=(13, 9))
    fig.suptitle(f'Filter: {label}')

    # Time domain
    ax[0, 0].plot(t, x, lw=0.5)
    ax[0, 0].set_title('Original signal')
    ax[0, 1].plot(t, y, lw=0.5, color='tab:orange')
    ax[0, 1].set_title('Filtered signal')
    for a in ax[0]:
        a.set_xlabel('Time (s)')
        a.set_ylabel('Amplitude')

    # FFT spectra
    ax[1, 0].plot(f_x, X_db, lw=0.5, label='original')
    ax[1, 0].plot(f_y, Y_db, lw=0.5, label='filtered', alpha=0.8)
    ax[1, 0].set_title('Magnitude spectrum (FFT)')
    ax[1, 0].set_xlabel('Frequency (Hz)')
    ax[1, 0].set_ylabel('Magnitude (dB)')
    ax[1, 0].set_xlim(0, fmax)
    ax[1, 0].legend()

    # Filter frequency response
    ax[1, 1].plot(w, H_db, color='tab:green')
    ax[1, 1].set_title('Filter frequency response')
    ax[1, 1].set_xlabel('Frequency (Hz)')
    ax[1, 1].set_ylabel('|H(f)| (dB)')
    ax[1, 1].set_xlim(0, fmax)
    ax[1, 1].set_ylim(-80, 10)
    ax[1, 1].grid(True)

    # Spectrograms
    for a, sig, title in ((ax[2, 0], x, 'Spectrogram - original'),
                          (ax[2, 1], y, 'Spectrogram - filtered')):
        a.specgram(sig, NFFT=1024, Fs=fs, noverlap=768, cmap='viridis')
        a.set_title(title)
        a.set_xlabel('Time (s)')
        a.set_ylabel('Frequency (Hz)')
        a.set_ylim(0, fmax)

    fig.tight_layout()
    plt.show()


def parse_args():
    p = argparse.ArgumentParser(description='Apply filters and FFT to a speech WAV file.')
    p.add_argument('wav', nargs='?', default=DEFAULT_WAV, help='input WAV file')
    p.add_argument('--filter', default='lowpass',
                   choices=['lowpass', 'highpass', 'bandpass', 'bandstop', 'preemph', 'moving'])
    p.add_argument('--cutoff', type=float, default=1000.0, help='cutoff for lowpass/highpass (Hz)')
    p.add_argument('--band', type=float, nargs=2, default=[300.0, 3400.0],
                   metavar=('F_LOW', 'F_HIGH'), help='band edges for bandpass/bandstop (Hz)')
    p.add_argument('--order', type=int, default=4, help='Butterworth filter order')
    p.add_argument('--alpha', type=float, default=0.97, help='pre-emphasis coefficient')
    p.add_argument('--taps', type=int, default=5, help='moving-average length')
    p.add_argument('--fmax', type=float, default=8000.0, help='max frequency shown in plots (Hz)')
    p.add_argument('--save', metavar='OUT.wav', help='save filtered signal to WAV')
    p.add_argument('--play', action='store_true', help='play original then filtered signal')
    p.add_argument('--no-plot', action='store_true', help='skip plotting')
    return p.parse_args()


def main():
    args = parse_args()

    x, fs = load_wav(args.wav)
    print(f'Loaded {args.wav}: {len(x)} samples, {fs} Hz, {len(x) / fs:.2f} s')

    y, coeffs, label = apply_filter(x, fs, args)
    print(f'Applied filter: {label}')

    # Report the dominant frequency before and after filtering
    for name, sig in (('original', x), ('filtered', y)):
        f, mag_db = compute_fft(sig, fs)
        print(f'  {name:8s}: peak at {f[np.argmax(mag_db)]:.1f} Hz, '
              f'RMS = {np.sqrt(np.mean(sig ** 2)):.4f}')

    if args.save:
        peak = np.max(np.abs(y))
        out = y / peak * 0.99 if peak > 1.0 else y  # avoid clipping
        sf.write(args.save, out, fs)
        print(f'Saved filtered signal to {args.save}')

    if args.play:
        if sd is None:
            print('Playback skipped: sounddevice not available.')
        else:
            print('Playing original...')
            sd.play(x, fs)
            sd.wait()
            print('Playing filtered...')
            sd.play(y / max(np.max(np.abs(y)), 1e-9) * 0.9, fs)
            sd.wait()

    if not args.no_plot:
        plot_results(x, y, fs, coeffs, label, min(args.fmax, fs / 2))


if __name__ == '__main__':
    main()
