"""
Sound Generator - Creates whoosh/transition sounds
"""

import numpy as np
import os
from typing import Optional


class SoundGenerator:
    """Generate transition sound effects"""

    def __init__(self, sample_rate: int = 44100):
        self.sample_rate = sample_rate

    def generate_whoosh(self, output_path: str, duration: float = 0.5) -> bool:
        """
        Generate a whoosh/swipe sound effect

        Args:
            output_path: Path to save the audio file
            duration: Duration in seconds

        Returns:
            True if successful, False otherwise
        """
        try:
            # Import wave module for writing audio
            import wave

            # Generate whoosh sound - white noise with frequency sweep
            samples = int(self.sample_rate * duration)
            t = np.linspace(0, duration, samples)

            # Create a frequency sweep from 2000Hz to 200Hz (whoosh effect)
            freq_start = 2000
            freq_end = 200
            freq = np.linspace(freq_start, freq_end, samples)

            # Generate tone with decreasing frequency
            audio = np.sin(2 * np.pi * freq * t)

            # Add noise for whoosh effect
            noise = np.random.normal(0, 0.3, samples)
            audio = audio * 0.5 + noise * 0.5

            # Apply envelope (fade in/fade out)
            envelope = np.ones(samples)
            fade_samples = int(samples * 0.1)
            envelope[:fade_samples] = np.linspace(0, 1, fade_samples)
            envelope[-fade_samples:] = np.linspace(1, 0, fade_samples)

            audio = audio * envelope

            # Normalize
            audio = audio / np.max(np.abs(audio))

            # Convert to 16-bit PCM
            audio = (audio * 32767).astype(np.int16)

            # Write WAV file
            with wave.open(output_path, 'w') as wav_file:
                wav_file.setnchannels(1)  # Mono
                wav_file.setsampwidth(2)  # 16-bit
                wav_file.setframerate(self.sample_rate)
                wav_file.writeframes(audio.tobytes())

            return True

        except Exception as e:
            print(f"Error generating whoosh sound: {e}")
            return False

    def generate_click(self, output_path: str, duration: float = 0.1) -> bool:
        """
        Generate a click/pop sound

        Args:
            output_path: Path to save the audio file
            duration: Duration in seconds

        Returns:
            True if successful, False otherwise
        """
        try:
            import wave

            samples = int(self.sample_rate * duration)
            t = np.linspace(0, duration, samples)

            # Sharp click sound
            freq = 1000
            audio = np.sin(2 * np.pi * freq * t)

            # Very quick fade out
            envelope = np.exp(-t * 30)
            audio = audio * envelope

            # Normalize
            audio = audio / np.max(np.abs(audio))
            audio = (audio * 32767).astype(np.int16)

            # Write WAV file
            with wave.open(output_path, 'w') as wav_file:
                wav_file.setnchannels(1)
                wav_file.setsampwidth(2)
                wav_file.setframerate(self.sample_rate)
                wav_file.writeframes(audio.tobytes())

            return True

        except Exception as e:
            print(f"Error generating click sound: {e}")
            return False


if __name__ == "__main__":
    # Test sound generation
    generator = SoundGenerator()

    os.makedirs("../assets", exist_ok=True)

    print("Generating whoosh sound...")
    if generator.generate_whoosh("../assets/whoosh.wav"):
        print("✓ Whoosh sound created: assets/whoosh.wav")

    print("Generating click sound...")
    if generator.generate_click("../assets/click.wav"):
        print("✓ Click sound created: assets/click.wav")
