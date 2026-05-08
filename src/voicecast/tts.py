import math
import wave
from pathlib import Path


_SAMPLE_RATE = 22_050


def synthesize_demo_audio(script: str, output_path: Path) -> Path:
    """Create a tiny dependency-free WAV placeholder for local MVP/testing.

    The project is structured so this can later be swapped with VibeVoice,
    edge-tts, ElevenLabs, or another provider without changing the API/UI.
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    duration_seconds = min(12.0, max(1.2, len(script) / 95))
    total_samples = int(_SAMPLE_RATE * duration_seconds)

    with wave.open(str(output_path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(_SAMPLE_RATE)
        for sample_index in range(total_samples):
            # Soft two-tone beep pattern. Safe, deterministic, and CI-friendly.
            t = sample_index / _SAMPLE_RATE
            frequency = 440 if int(t * 2) % 2 == 0 else 554
            amplitude = int(9000 * math.sin(2 * math.pi * frequency * t))
            wav.writeframesraw(amplitude.to_bytes(2, byteorder="little", signed=True))

    return output_path
