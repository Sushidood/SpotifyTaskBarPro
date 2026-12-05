"""
Shazam Audio Identification Helper Script
Spawned on-demand by Spotify Mini Bar so that heavy audio and AI libraries
(shazamio, pyaudiowpatch, aiohttp, etc.) do NOT stay resident in Spotify Mini Bar's process RAM.
Once identification completes, this process prints JSON and exits, freeing 100% of its memory.
"""

import sys
import io
import wave
import json
import asyncio

def record_loopback_audio(duration_sec=3.5):
    import pyaudiowpatch as pyaudio
    p = pyaudio.PyAudio()
    try:
        wasapi_info = p.get_host_api_info_by_type(pyaudio.paWASAPI)
        default_speakers = p.get_device_info_by_index(wasapi_info['defaultOutputDevice'])
        if not default_speakers['isLoopbackDevice']:
            for loopback in p.get_loopback_device_info_generator():
                if default_speakers['name'] in loopback['name']:
                    default_speakers = loopback
                    break

        channels = default_speakers['maxInputChannels']
        rate = int(default_speakers['defaultSampleRate'])
        stream = p.open(
            format=pyaudio.paInt16,
            channels=channels,
            rate=rate,
            input=True,
            input_device_index=default_speakers['index'],
            frames_per_buffer=1024
        )

        frames = []
        total_chunks = int(rate / 1024 * duration_sec)
        for _ in range(total_chunks):
            data = stream.read(1024)
            frames.append(data)

        stream.stop_stream()
        stream.close()

        wav_io = io.BytesIO()
        with wave.open(wav_io, 'wb') as wf:
            wf.setnchannels(channels)
            wf.setsampwidth(p.get_sample_size(pyaudio.paInt16))
            wf.setframerate(rate)
            wf.writeframes(b''.join(frames))
        return wav_io.getvalue()
    finally:
        p.terminate()

async def recognize(wav_bytes):
    from shazamio import Shazam
    shazam = Shazam()
    try:
        return await shazam.recognize(wav_bytes)
    except Exception:
        return None

def main():
    try:
        wav_bytes = record_loopback_audio(3.5)
        res = asyncio.run(recognize(wav_bytes))
        track = res.get('track') if res else None
        if track:
            out = {
                'success': True,
                'title': track.get('title', 'Unknown Track'),
                'artist': track.get('subtitle', 'Unknown Artist')
            }
        else:
            out = {
                'success': False,
                'title': 'Track Not Found',
                'artist': 'No matching song or audio was silent'
            }
    except Exception as e:
        out = {
            'success': False,
            'title': 'Recognition Error',
            'artist': str(e)[:30]
        }

    output_json = json.dumps(out, ensure_ascii=False)
    # Write directly to raw buffer with UTF-8 to prevent Windows CMD/CP1254 crashes
    try:
        sys.stdout.buffer.write((output_json + "\n").encode('utf-8'))
        sys.stdout.buffer.flush()
    except Exception:
        print(output_json)

if __name__ == '__main__':
    main()
