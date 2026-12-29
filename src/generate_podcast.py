#!/usr/bin/env python3
"""Génère le podcast audio en français (.mp3) et optionnellement une vidéo .mp4 pour YouTube."""

from __future__ import annotations

import asyncio
import math
import os
import re
import struct
import tempfile
import wave
from pathlib import Path

import av

VOICE_CLAIRE = os.environ.get("TTS_VOICE_CLAIRE", "fr-FR-VivienneMultilingualNeural")
VOICE_THOMAS = os.environ.get("TTS_VOICE_THOMAS", "fr-FR-HenriNeural")


def _clean_spoken_text(text: str) -> str:
    """Nettoie le texte destiné au TTS (supprime markdown, didascalies et étiquettes résiduelles)."""
    text = re.sub(r"\[[^\]]{1,80}\]", " ", text)
    text = re.sub(r"[*_`#]+", "", text)
    text = re.sub(r"^(?:Claire|Thomas)\s*[:\-–—]\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def parse_dialogue(script: str) -> list[tuple[str, str]]:
    """Découpe le script en tours (speaker, texte) sans jamais lire 'Claire:' ou 'Thomas:'."""
    cleaned_lines: list[str] = []
    for raw_line in script.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if re.match(r"^[-=_]{3,}$", line):
            continue
        if re.match(
            r"^(?:#+\s*)?(?:\*\*)?(?:chapitre|partie|section|séquence|intro(?:duction)?|outro|conclusion)\b.{0,80}$",
            line,
            flags=re.IGNORECASE,
        ) and not re.match(r"^(?:Claire|Thomas)\s*:", line, flags=re.IGNORECASE):
            continue
        cleaned_lines.append(line)

    full_text = "\n".join(cleaned_lines)
    pattern = re.compile(
        r"(?:^|(?<=\n)|(?<=\s))[-*•#>\s]*(?:\*\*|__)?(Claire|Thomas)(?:\*\*|__)?\s*:(?:\s*)",
        flags=re.IGNORECASE,
    )
    parts = pattern.split(full_text)

    turns: list[tuple[str, str]] = []
    leading = _clean_spoken_text(parts[0])
    if leading:
        turns.append(("Claire", leading))

    for i in range(1, len(parts) - 1, 2):
        speaker = parts[i].capitalize()
        spoken = _clean_spoken_text(parts[i + 1])
        if spoken:
            turns.append((speaker, spoken))

    return turns

def generate_jingle_wav(wav_path: Path, duration_sec: float = 2.6, sample_rate: int = 24000) -> None:
    """Génère un court jingle acoustique doux (accord majeur arpégé) sans dépendance externe."""
    notes = [261.63, 329.63, 392.00, 523.25]  # C4, E4, G4, C5
    total_samples = int(duration_sec * sample_rate)
    samples = [0.0] * total_samples

    for idx, freq in enumerate(notes):
        start_t = idx * 0.24
        start_i = int(start_t * sample_rate)
        note_len = int(1.6 * sample_rate)
        for j in range(note_len):
            pos = start_i + j
            if pos >= total_samples:
                break
            t = j / sample_rate
            env = min(1.0, t / 0.03) * math.exp(-2.8 * t)
            tone = 0.22 * (math.sin(2 * math.pi * freq * t) + 0.25 * math.sin(4 * math.pi * freq * t))
            samples[pos] += tone * env

    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        pcm = bytearray()
        for s in samples:
            clamped = max(-0.95, min(0.95, s))
            pcm.extend(struct.pack("<h", int(clamped * 32767)))
        wf.writeframes(bytes(pcm))


async def _synthesize_edge_tts_turns(turns: list[tuple[str, str]], tmp_dir: Path) -> list[Path]:
    import edge_tts

    sem = asyncio.Semaphore(4)

    async def synth_one(idx: int, speaker: str, text: str) -> Path:
        voice = VOICE_CLAIRE if speaker == "Claire" else VOICE_THOMAS
        out_file = tmp_dir / f"turn_{idx:04d}.mp3"
        async with sem:
            communicate = edge_tts.Communicate(text=text, voice=voice, rate="+2%")
            await communicate.save(str(out_file))
        return out_file

    tasks = [synth_one(idx, speaker, text) for idx, (speaker, text) in enumerate(turns)]
    return list(await asyncio.gather(*tasks))


def concat_audio_to_mp3(input_paths: list[Path], output_mp3: Path, pause_ms: int = 240) -> float:
    """Assemble des segments audio (formats variés WAV/MP3) en MP3 128 kbps stéréo 44.1 kHz via PyAV."""
    output_mp3.parent.mkdir(parents=True, exist_ok=True)
    target_rate = 44100
    target_layout = "stereo"

    out_container = av.open(str(output_mp3), mode="w")
    out_stream = out_container.add_stream("libmp3lame", rate=target_rate, layout=target_layout)
    out_stream.bit_rate = 128000

    total_samples = 0
    silence_samples = int(target_rate * (pause_ms / 1000.0))

    def emit_silence(n_samples: int) -> None:
        nonlocal total_samples
        chunk = 1152
        remaining = n_samples
        while remaining > 0:
            cur = min(chunk, remaining)
            frame = av.AudioFrame(format="s16p", layout=target_layout, samples=cur)
            frame.sample_rate = target_rate
            for plane in frame.planes:
                plane.update(bytes(plane.buffer_size))
            frame.pts = total_samples
            total_samples += cur
            for pkt in out_stream.encode(frame):
                out_container.mux(pkt)
            remaining -= cur

    valid_paths = [p for p in input_paths if p.exists() and p.stat().st_size > 0]
    for idx, src_path in enumerate(valid_paths):
        resampler = av.AudioResampler(format="s16p", layout=target_layout, rate=target_rate)
        in_container = av.open(str(src_path))
        for frame in in_container.decode(audio=0):
            frame.pts = None
            for resampled in resampler.resample(frame):
                resampled.pts = total_samples
                total_samples += resampled.samples
                for pkt in out_stream.encode(resampled):
                    out_container.mux(pkt)
        for resampled in resampler.resample(None):
            resampled.pts = total_samples
            total_samples += resampled.samples
            for pkt in out_stream.encode(resampled):
                out_container.mux(pkt)
        in_container.close()
        if idx < len(valid_paths) - 1:
            emit_silence(silence_samples)

    for pkt in out_stream.encode(None):
        out_container.mux(pkt)
    out_container.close()

    return total_samples / float(target_rate)


def tag_mp3(mp3_path: Path, title: str, edition_date: str, cover_path: Path | None = None) -> None:
    try:
        from mutagen.id3 import APIC, ID3, TALB, TCON, TIT2, TPE1
        from mutagen.mp3 import MP3
    except ImportError:
        return

    audio = MP3(str(mp3_path), ID3=ID3)
    try:
        audio.add_tags()
    except Exception:
        pass
    audio.tags.add(TIT2(encoding=3, text=title))
    audio.tags.add(TPE1(encoding=3, text="La Matinale Éco & Monde"))
    audio.tags.add(TALB(encoding=3, text=f"Édition {edition_date}"))
    audio.tags.add(TCON(encoding=3, text="Podcast"))
    if cover_path and cover_path.exists():
        audio.tags.add(
            APIC(
                encoding=3,
                mime="image/png",
                type=3,
                desc="Cover",
                data=cover_path.read_bytes(),
            )
        )
    audio.save()


def export_youtube_mp4(mp3_path: Path, cover_path: Path, mp4_path: Path) -> Path:
    """Crée une vidéo 1080x1080/1920x1080 prête pour un import YouTube direct."""
    from PIL import Image

    mp4_path.parent.mkdir(parents=True, exist_ok=True)
    bg = Image.new("RGB", (1920, 1080), "#0B132B")
    cover = Image.open(cover_path).convert("RGB").resize((920, 920), Image.Resampling.LANCZOS)
    bg.paste(cover, (500, 80))

    in_audio = av.open(str(mp3_path))
    duration_sec = float(in_audio.duration / av.time_base) if in_audio.duration else 480.0

    out = av.open(str(mp4_path), mode="w")
    v_stream = out.add_stream("libx264", rate=1)
    v_stream.width = 1920
    v_stream.height = 1080
    v_stream.pix_fmt = "yuv420p"

    a_stream = out.add_stream("aac", rate=44100, layout="stereo")
    a_stream.bit_rate = 128000

    video_frame = av.VideoFrame.from_image(bg).reformat(format="yuv420p")
    total_video_frames = max(1, int(math.ceil(duration_sec)))
    for sec in range(total_video_frames):
        video_frame.pts = sec
        for pkt in v_stream.encode(video_frame):
            out.mux(pkt)
    for pkt in v_stream.encode(None):
        out.mux(pkt)

    resampler = av.AudioResampler(format="fltp", layout="stereo", rate=44100)
    a_pts = 0
    for frame in in_audio.decode(audio=0):
        for rframe in resampler.resample(frame):
            rframe.pts = a_pts
            a_pts += rframe.samples
            for pkt in a_stream.encode(rframe):
                out.mux(pkt)
    for rframe in resampler.resample(None):
        rframe.pts = a_pts
        a_pts += rframe.samples
        for pkt in a_stream.encode(rframe):
            out.mux(pkt)
    for pkt in a_stream.encode(None):
        out.mux(pkt)

    in_audio.close()
    out.close()
    return mp4_path


def build_podcast_audio(
    script: str,
    output_mp3: Path,
    title: str,
    edition_date: str,
    cover_path: Path | None = None,
) -> float:
    turns = parse_dialogue(script)
    if not turns:
        raise ValueError("Le script podcast est vide.")

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        intro_wav = tmp_dir / "intro.wav"
        outro_wav = tmp_dir / "outro.wav"
        generate_jingle_wav(intro_wav, duration_sec=2.4)
        generate_jingle_wav(outro_wav, duration_sec=2.4)

        speech_segments = asyncio.run(_synthesize_edge_tts_turns(turns, tmp_dir))
        all_segments = [intro_wav, *speech_segments, outro_wav]
        duration_sec = concat_audio_to_mp3(all_segments, output_mp3)

    tag_mp3(output_mp3, title=title, edition_date=edition_date, cover_path=cover_path)
    return duration_sec
