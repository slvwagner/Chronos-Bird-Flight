"""Confirmed camera setting and playback clock for this recording."""

CAPTURE_FPS = 1069
PLAYBACK_FPS = 60
WIDTH, HEIGHT = 1280, 1024


def capture_ms(frames):
    """Convert elapsed camera frames to milliseconds, without rounding."""
    return frames * 1000 / CAPTURE_FPS


def hz(period_frames):
    return CAPTURE_FPS / period_frames


def speed_m_s(sweep_cm, frames):
    return sweep_cm * CAPTURE_FPS / (100 * frames)
