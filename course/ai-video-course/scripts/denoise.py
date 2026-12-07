#!/usr/bin/env python3
"""人声降噪（频谱门限，类似 noisereduce）：从说话停顿里自动取底噪样本，把底噪压下去，只留人声。
用法：denoise.py 输入(音/视频) 输出.wav [压低dB=20]
"""
import subprocess, sys, numpy as np
src, out = sys.argv[1], sys.argv[2]
RED = float(sys.argv[3]) if len(sys.argv) > 3 else 20.0
SR, N, HOP = 48000, 2048, 512
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.float32).astype(np.float64)
win = np.hanning(N)
nfr = 1 + (len(x) - N) // HOP
X = np.stack([np.fft.rfft(x[i * HOP:i * HOP + N] * win) for i in range(nfr)])
mag = np.abs(X)
# 底噪样本：能量最低的 8% 帧
e = mag.sum(1); quiet = e <= np.percentile(e, 8)
nm, ns = mag[quiet].mean(0), mag[quiet].std(0)
thr = nm + 1.8 * ns
mask = (mag > thr).astype(float)
# 平滑掩码（时间 ±3 帧、频率 ±2 格），避免「水声」
k_t, k_f = np.ones(7) / 7, np.ones(5) / 5
mask = np.apply_along_axis(lambda c: np.convolve(c, k_t, 'same'), 0, mask)
mask = np.apply_along_axis(lambda r: np.convolve(r, k_f, 'same'), 1, mask)
floor = 10 ** (-RED / 20)
G = floor + (1 - floor) * np.clip(mask, 0, 1)
Y = X * G
y = np.zeros(len(x)); wsum = np.zeros(len(x))
for i in range(nfr):
    y[i * HOP:i * HOP + N] += np.fft.irfft(Y[i], N) * win; wsum[i * HOP:i * HOP + N] += win ** 2
y /= np.maximum(wsum, 1e-6)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s16le', out], input=y.astype(np.float64).tobytes(), check=True)
print('降噪完成', out, f'底噪压低 {RED:.0f} dB')
