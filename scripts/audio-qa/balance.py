"""Measurements of how an episode's audio is balanced between the left and right channels.
Judging them (pass/fail) is left to judge.py.

What does it measure?
  - Each channel's level in every 1-second window, ignoring pauses (see audible_windows())
  - Lopsided seconds: windows where one channel is more than LOPSIDED_DB louder than the
    other. A host panned to one side makes every second that host speaks lopsided.
  - The overall level difference between the channels
  - Cancelling seconds: windows where mixing the channels together loses most of their
    power, which happens when one channel's polarity is flipped. Mixing to mono (the fix
    for lopsided audio) would make those seconds go quiet.

The episode is decoded once, to 8 kHz stereo (balance doesn't need high frequencies)."""

import subprocess

import numpy as np

from common import PCM_RATE, audible_windows

LOPSIDED_DB = 3               # A second with a bigger left/right difference is lopsided
CANCELLING_MIX_RATIO = 0.25   # A second cancels when mixing keeps less than this fraction of the
                              # channels' power. Identical channels keep 1, a voice in one
                              # channel only keeps 0.5, a flipped channel keeps ~0.


def channel_count(path):
    result = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a:0',
                             '-show_entries', 'stream=channels', '-of', 'csv=p=0', path],
                            capture_output=True, text=True)
    if result.returncode != 0 or not result.stdout.strip().isdigit():
        raise RuntimeError(f'ffprobe found no audio channels in {path}:\n{result.stderr[-2000:]}')
    return int(result.stdout.strip())


def window_power(path):
    """Power of the left channel, the right channel, and their mono mix in each 1-second
    window: an (n, 3) array"""
    result = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-v', 'error', '-i', path,
                             '-map', '0:a:0', '-ar', str(PCM_RATE), '-f', 'f32le', '-'],
                            capture_output=True)
    if result.returncode != 0:
        raise RuntimeError(f'ffmpeg failed on {path}:\n{result.stderr.decode(errors="replace")[-2000:]}')
    samples = np.frombuffer(result.stdout, dtype='<f4').reshape(-1, 2)
    count = len(samples) // PCM_RATE
    if count == 0:
        raise RuntimeError(f'No audio decoded from {path}')
    windows = samples[:count * PCM_RATE].reshape(count, PCM_RATE, 2).astype(np.float64)
    windows -= windows.mean(axis=1, keepdims=True)
    windows = np.concatenate([windows, windows.mean(axis=2, keepdims=True)], axis=2)
    return (windows * windows).mean(axis=1)


def stretches(seconds):
    """Group sorted second indexes into [start, end) runs, allowing 1-second gaps (a breath
    between words)"""
    runs = []
    for s in seconds:
        if runs and s - runs[-1][1] <= 2:
            runs[-1][1] = s
        else:
            runs.append([s, s])
    return [[float(start), float(end + 1)] for start, end in runs]


def measure_balance(path):
    channels = channel_count(path)
    if channels == 1:
        return {'channels': 1}
    if channels != 2:
        raise RuntimeError(f'{path} has {channels} channels; only mono and stereo can be checked')

    power = window_power(path)
    db = 10 * np.log10(power[:, :2] + 1e-12)
    active = audible_windows(db.max(axis=1))
    audible = int(active.sum())
    difference = db[:, 0] - db[:, 1]  # Positive: left is louder
    lopsided = active & (np.abs(difference) > LOPSIDED_DB)
    mix_ratio = power[:, 2] / ((power[:, 0] + power[:, 1]) / 2 + 1e-12)
    cancelling = active & (mix_ratio < CANCELLING_MIX_RATIO)
    return {
        'channels': 2,
        'audible_seconds': audible,
        'overall_db': float(10 * np.log10((power[active, 0].mean() + 1e-12) / (power[active, 1].mean() + 1e-12)))
                      if audible else 0.0,
        'lopsided_fraction': float(lopsided.sum() / audible) if audible else 0.0,
        'left_louder_seconds': int((lopsided & (difference > 0)).sum()),
        'right_louder_seconds': int((lopsided & (difference < 0)).sum()),
        'typical_lopsided_db': float(np.median(np.abs(difference[lopsided]))) if lopsided.any() else None,
        'lopsided_regions': stretches(np.flatnonzero(lopsided)),
        'cancelling_fraction': float(cancelling.sum() / audible) if audible else 0.0,
    }
