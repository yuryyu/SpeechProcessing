# ''' FFT example '''
import numpy as np
import matplotlib.pyplot as plt
import scipy.fftpack

# Sinus frequency (Hz)
F1 = 50.0
F2 = 120.0
# Number of samplepoints
N = 600
# sample spacing
T = 1.0 / 800.0
x = np.linspace(0.0, N*T, N)

y = np.sin(F1 * 2.0*np.pi*x) + 1.5*np.sin(F2 * 2.0*np.pi*x)
yf = scipy.fftpack.fft(y)
xf = np.linspace(0.0, 1.0/(2.0*T), N//2)

fig, ax = plt.subplots()
ax.plot(xf, 2.0/N * np.abs(yf[:N//2]))
plt.show()
