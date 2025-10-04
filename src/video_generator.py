"""
Video Generator Module
Converts images to videos with Ken Burns effect using FFmpeg
"""

import subprocess
import os
from typing import Optional
import numpy as np


class VideoGenerator:
    """Creates videos from images with zoom/pan effects"""

    def __init__(self, config: dict):
        self.config = config
        self.width = config['video']['width']
        self.height = config['video']['height']
        self.duration = config['video']['duration']
        self.fps = config['video']['fps']
        self.zoom_intensity = config['video']['zoom_intensity']
        self.music_config = config.get('music', {})

    def _generate_whoosh_sound(self, output_path: str, duration: float = 0.5) -> bool:
        """Generate whoosh transition sound"""
        try:
            import wave
            sample_rate = 44100
            samples = int(sample_rate * duration)
            t = np.linspace(0, duration, samples)

            # Frequency sweep for whoosh
            freq = np.linspace(2000, 200, samples)
            audio = np.sin(2 * np.pi * freq * t)

            # Add noise
            noise = np.random.normal(0, 0.3, samples)
            audio = audio * 0.5 + noise * 0.5

            # Envelope
            envelope = np.ones(samples)
            fade_samples = int(samples * 0.1)
            envelope[:fade_samples] = np.linspace(0, 1, fade_samples)
            envelope[-fade_samples:] = np.linspace(1, 0, fade_samples)
            audio = audio * envelope

            # Normalize and convert to 16-bit
            audio = audio / np.max(np.abs(audio))
            audio = (audio * 32767).astype(np.int16)

            with wave.open(output_path, 'w') as wav_file:
                wav_file.setnchannels(1)
                wav_file.setsampwidth(2)
                wav_file.setframerate(sample_rate)
                wav_file.writeframes(audio.tobytes())
            return True
        except Exception as e:
            print(f"Error generating whoosh: {e}")
            return False

    def _check_ffmpeg(self) -> bool:
        """Check if FFmpeg is installed"""
        try:
            subprocess.run(['ffmpeg', '-version'],
                         stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE,
                         check=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False

    def create_two_part_video(self, image1_path: str, image2_path: str, output_path: str,
                             music_path: Optional[str] = None) -> bool:
        """
        Create 2-part video with subtle zoom and watermark
        Part 1 (0-3.5s): image1 with subtle zoom + fade out
        Part 2 (3.5-8s): image2 with subtle zoom + fade in

        Args:
            image1_path: Path to first image (title)
            image2_path: Path to second image (description)
            output_path: Path for output video
            music_path: Optional path to background music

        Returns:
            True if successful, False otherwise
        """
        if not self._check_ffmpeg():
            print("ERROR: FFmpeg is not installed. Please install it first:")
            print("  brew install ffmpeg")
            return False

        if not os.path.exists(image1_path) or not os.path.exists(image2_path):
            print(f"Error: Images not found")
            return False

        try:
            # Optimized pacing: 3.5s title + 4.5s description
            duration1 = 3.5
            duration2 = 4.5
            fade_duration = 0.5

            # Create temp directory
            temp_dir = os.path.dirname(output_path) if os.path.dirname(output_path) else '.'
            temp1 = os.path.abspath(os.path.join(temp_dir, 'temp_part1.mp4'))
            temp2 = os.path.abspath(os.path.join(temp_dir, 'temp_part2.mp4'))

            # Watermark text setup
            watermark_text = self.config['branding']['brand_name']

            # Part 1: Subtle zoom 1.0 to 1.05 + fade out + watermark
            zoom_filter1 = (
                f"zoompan=z='min(1+0.05*(on/{self.fps}/{duration1}),1.05)':"
                f"d={int(duration1 * self.fps)}:"
                f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
                f"s={self.width}x{self.height}:fps={self.fps}"
            )

            watermark_filter = (
                f"drawtext=text='{watermark_text}':"
                f"fontsize=24:fontcolor=white@0.4:"
                f"x=(w-text_w)/2:y=h-th-30"
            )

            vf1 = f"{zoom_filter1},{watermark_filter},fade=t=out:st={duration1-fade_duration}:d={fade_duration}"

            cmd1 = [
                'ffmpeg', '-loop', '1', '-i', image1_path,
                '-vf', vf1,
                '-t', str(duration1),
                '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
                '-preset', 'medium', '-crf', '23',
                '-y', temp1
            ]

            result = subprocess.run(cmd1, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            if result.returncode != 0:
                print(f"FFmpeg error (part 1): {result.stderr}")
                return False

            # Part 2: Subtle zoom 1.0 to 1.05 + fade in + watermark
            zoom_filter2 = (
                f"zoompan=z='min(1+0.05*(on/{self.fps}/{duration2}),1.05)':"
                f"d={int(duration2 * self.fps)}:"
                f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
                f"s={self.width}x{self.height}:fps={self.fps}"
            )

            vf2 = f"{zoom_filter2},{watermark_filter},fade=t=in:st=0:d={fade_duration}"

            cmd2 = [
                'ffmpeg', '-loop', '1', '-i', image2_path,
                '-vf', vf2,
                '-t', str(duration2),
                '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
                '-preset', 'medium', '-crf', '23',
                '-y', temp2
            ]

            result = subprocess.run(cmd2, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            if result.returncode != 0:
                print(f"FFmpeg error (part 2): {result.stderr}")
                return False

            # Concatenate parts
            concat_list = os.path.join(temp_dir, 'concat_list.txt')
            with open(concat_list, 'w') as f:
                f.write(f"file '{temp1}'\n")
                f.write(f"file '{temp2}'\n")

            # Generate whoosh sound for transition
            whoosh_path = os.path.join(temp_dir, 'whoosh.wav')
            self._generate_whoosh_sound(whoosh_path, duration=0.6)

            # Concatenate video parts with re-encoding to ensure compatibility
            temp_concat = os.path.join(temp_dir, 'temp_concat.mp4')
            cmd_concat = [
                'ffmpeg', '-f', 'concat', '-safe', '0', '-i', concat_list,
                '-c:v', 'libx264', '-preset', 'medium', '-crf', '23',
                '-pix_fmt', 'yuv420p', '-y', temp_concat
            ]
            result = subprocess.run(cmd_concat, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            if result.returncode != 0:
                print(f"Error concatenating: {result.stderr}")
                return False

            # Add whoosh sound at transition point (3.5s) + background music if enabled
            if music_path and os.path.exists(music_path) and self.music_config.get('enabled', False):
                volume = self.music_config.get('volume', 0.3)
                # Mix background music + whoosh at transition
                cmd_audio = [
                    'ffmpeg', '-i', temp_concat,
                    '-i', music_path,
                    '-i', whoosh_path,
                    '-filter_complex',
                    f'[1:a]volume={volume},atrim=0:{duration1+duration2}[music];'
                    f'[2:a]adelay={int(duration1*1000-300)}|{int(duration1*1000-300)}[whoosh];'
                    f'[music][whoosh]amix=inputs=2:duration=longest[a]',
                    '-map', '0:v', '-map', '[a]',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '128k',
                    '-t', str(duration1 + duration2),
                    '-y', output_path
                ]
            else:
                # Just add whoosh sound at transition
                cmd_audio = [
                    'ffmpeg', '-i', temp_concat,
                    '-i', whoosh_path,
                    '-filter_complex',
                    f'[1:a]adelay={int(duration1*1000-300)}|{int(duration1*1000-300)},apad=whole_dur={duration1+duration2}[whoosh]',
                    '-map', '0:v', '-map', '[whoosh]',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '128k',
                    '-t', str(duration1 + duration2),
                    '-y', output_path
                ]

            result = subprocess.run(cmd_audio, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

            # Clean up temp files
            for temp_file in [temp1, temp2, concat_list, whoosh_path, temp_concat]:
                if os.path.exists(temp_file):
                    os.remove(temp_file)

            if result.returncode == 0:
                print(f"2-part video created successfully: {output_path}")
                return True
            else:
                print(f"FFmpeg error (concat): {result.stderr}")
                return False

        except Exception as e:
            print(f"Error creating 2-part video: {e}")
            return False

    def create_video_with_ken_burns(self, image_path: str, output_path: str,
                                    music_path: Optional[str] = None) -> bool:
        """
        Create video with Ken Burns effect (zoom + pan)

        Args:
            image_path: Path to input image
            output_path: Path for output video
            music_path: Optional path to background music

        Returns:
            True if successful, False otherwise
        """
        if not self._check_ffmpeg():
            print("ERROR: FFmpeg is not installed. Please install it first:")
            print("  brew install ffmpeg")
            return False

        if not os.path.exists(image_path):
            print(f"Error: Image not found at {image_path}")
            return False

        try:
            # Calculate zoom parameters
            zoom_start = 1.0
            zoom_end = self.zoom_intensity

            # Ken Burns effect filter
            # This creates a subtle zoom-in with slight pan
            zoompan_filter = (
                f"zoompan=z='min(zoom+0.0015,{zoom_end})':d={self.duration * self.fps}:"
                f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
                f"s={self.width}x{self.height}:fps={self.fps}"
            )

            # Build FFmpeg command
            command = [
                'ffmpeg',
                '-loop', '1',
                '-i', image_path,
                '-vf', zoompan_filter,
                '-t', str(self.duration),
                '-c:v', 'libx264',
                '-pix_fmt', 'yuv420p',
                '-preset', 'medium',
                '-crf', '23',
                '-y'  # Overwrite output file
            ]

            # Add audio if provided
            if music_path and os.path.exists(music_path) and self.music_config.get('enabled', False):
                volume = self.music_config.get('volume', 0.3)
                command.extend([
                    '-i', music_path,
                    '-filter:a', f'volume={volume}',
                    '-shortest',
                    '-c:a', 'aac',
                    '-b:a', '128k'
                ])

            command.append(output_path)

            # Execute FFmpeg
            result = subprocess.run(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )

            if result.returncode == 0:
                print(f"Video created successfully: {output_path}")
                return True
            else:
                print(f"FFmpeg error: {result.stderr}")
                return False

        except Exception as e:
            print(f"Error creating video: {e}")
            return False

    def create_simple_video(self, image_path: str, output_path: str) -> bool:
        """
        Create a simple static video (fallback if Ken Burns fails)

        Args:
            image_path: Path to input image
            output_path: Path for output video

        Returns:
            True if successful, False otherwise
        """
        if not self._check_ffmpeg():
            print("ERROR: FFmpeg is not installed.")
            return False

        try:
            command = [
                'ffmpeg',
                '-loop', '1',
                '-i', image_path,
                '-c:v', 'libx264',
                '-t', str(self.duration),
                '-pix_fmt', 'yuv420p',
                '-vf', f'scale={self.width}:{self.height}',
                '-y',
                output_path
            ]

            result = subprocess.run(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )

            if result.returncode == 0:
                print(f"Simple video created: {output_path}")
                return True
            else:
                print(f"FFmpeg error: {result.stderr}")
                return False

        except Exception as e:
            print(f"Error creating simple video: {e}")
            return False

    def add_background_music(self, video_path: str, music_path: str, output_path: str) -> bool:
        """
        Add background music to existing video

        Args:
            video_path: Path to input video
            music_path: Path to music file
            output_path: Path for output video

        Returns:
            True if successful, False otherwise
        """
        if not os.path.exists(video_path) or not os.path.exists(music_path):
            print("Error: Video or music file not found")
            return False

        try:
            volume = self.music_config.get('volume', 0.3)

            command = [
                'ffmpeg',
                '-i', video_path,
                '-i', music_path,
                '-filter_complex', f'[1:a]volume={volume}[a];[0:a][a]amix=inputs=2:duration=shortest',
                '-c:v', 'copy',
                '-c:a', 'aac',
                '-y',
                output_path
            ]

            result = subprocess.run(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )

            if result.returncode == 0:
                print(f"Music added successfully: {output_path}")
                return True
            else:
                print(f"FFmpeg error: {result.stderr}")
                return False

        except Exception as e:
            print(f"Error adding music: {e}")
            return False


if __name__ == "__main__":
    # Test the video generator
    import json

    with open('../config.json', 'r') as f:
        config = json.load(f)

    generator = VideoGenerator(config)

    # Check FFmpeg
    if generator._check_ffmpeg():
        print("✓ FFmpeg is installed and ready")
    else:
        print("✗ FFmpeg is NOT installed. Install with: brew install ffmpeg")
