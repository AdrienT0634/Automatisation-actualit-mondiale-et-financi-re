#!/usr/bin/env python3
"""Orchestrateur quotidien : collecte -> synthèse 8 min -> podcast MP3 -> RSS YouTube Music -> e-mail."""

from __future__ import annotations

import argparse
import datetime as dt
import os
from pathlib import Path

from fetch_news import collect_daily_context
from generate_briefing import count_words, generate_with_gemini, render_html_email
from generate_podcast import build_podcast_audio, export_youtube_mp4
from send_email import send_briefing_email
from update_rss import register_episode


def main() -> None:
    parser = argparse.ArgumentParser(description="La Matinale Éco & Monde")
    parser.add_argument("--date", help="Date d'édition YYYY-MM-DD (défaut : aujourd'hui Europe/Paris)")
    parser.add_argument("--skip-email", action="store_true", help="Ne pas envoyer l'e-mail")
    parser.add_argument("--skip-audio", action="store_true", help="Ne pas générer le MP3")
    parser.add_argument("--export-mp4", action="store_true", help="Exporter aussi une vidéo MP4 1080p")
    parser.add_argument("--attach-mp3", action="store_true", help="Joindre le MP3 à l'e-mail")
    args = parser.parse_args()

    root = Path(__file__).resolve().parent.parent
    docs_dir = root / "docs"
    out_dir = root / "output"
    out_dir.mkdir(parents=True, exist_ok=True)

    target_date = dt.date.fromisoformat(args.date) if args.date else None
    print("[1/5] Collecte des actualités et données boursières...")
    context = collect_daily_context(target_date=target_date)
    edition_date = context["edition_date"]

    print("[2/5] Synthèse éditoriale (8 min lecture + script podcast)...")
    model = os.environ.get("GEMINI_MODEL") or "gemini-helium"
    briefing = generate_with_gemini(context, model=model)
    words = count_words(briefing)
    print(f"      Briefing écrit : {words} mots (~{max(1, round(words / 225))} min)")

    base_url = (os.environ.get("PODCAST_BASE_URL") or "").rstrip("/")
    youtube_music_url = os.environ.get("YOUTUBE_MUSIC_PODCAST_URL") or None
    mp3_filename = f"matinale-{edition_date}.mp3"
    mp3_path = docs_dir / "episodes" / mp3_filename
    cover_path = docs_dir / "cover.png"

    (out_dir / f"{edition_date}_script.txt").write_text(briefing.podcast_script, encoding="utf-8")

    podcast_url = f"{base_url}/episodes/{mp3_filename}" if base_url else None
    if not args.skip_audio:
        print("[3/5] Génération du podcast français (MP3)...")
        duration_sec = build_podcast_audio(
            script=briefing.podcast_script,
            output_mp3=mp3_path,
            title=f"Édition du {edition_date} — {briefing.subject}",
            edition_date=edition_date,
            cover_path=cover_path if cover_path.exists() else None,
        )
        print(f"      MP3 généré : {mp3_path} ({duration_sec / 60:.1f} min)")

        if args.export_mp4 and cover_path.exists():
            mp4_path = out_dir / f"matinale-{edition_date}.mp4"
            export_youtube_mp4(mp3_path, cover_path, mp4_path)
            print(f"      MP4 YouTube exporté : {mp4_path}")

        if base_url:
            print("[4/5] Mise à jour du flux RSS YouTube Music...")
            owner_email = os.environ.get("PODCAST_OWNER_EMAIL") or os.environ.get("RECIPIENT_EMAIL", "podcast@example.com")
            register_episode(
                docs_dir=docs_dir,
                base_url=base_url,
                edition_date=edition_date,
                title=f"Édition du {edition_date} — {briefing.subject}",
                summary=briefing.episode_summary,
                mp3_filename=mp3_filename,
                mp3_size_bytes=mp3_path.stat().st_size,
                duration_sec=duration_sec,
                owner_email=owner_email,
            )

    html_body = render_html_email(
        briefing=briefing,
        markets=context["markets"],
        edition_date=edition_date,
        podcast_url=podcast_url,
        youtube_music_url=youtube_music_url,
    )
    html_out = out_dir / f"{edition_date}_newsletter.html"
    html_out.write_text(html_body, encoding="utf-8")

    if not args.skip_email:
        print("[5/5] Envoi de l'e-mail matinal...")
        recipient = os.environ.get("RECIPIENT_EMAIL")
        if not recipient:
            raise RuntimeError("RECIPIENT_EMAIL manquant dans les secrets/variables d'environnement.")
        plain = (
            f"{briefing.subject}\n\n{briefing.executive_summary}\n\n"
            f"MONDE\n{briefing.world_news_markdown}\n\n"
            f"FRANCE\n{briefing.france_news_markdown}\n\n"
            f"BOURSE\n{briefing.markets_trend_summary}\n\n"
            f"INDICATEURS\n{briefing.forward_indicators_markdown}\n"
        )
        send_briefing_email(
            recipient=recipient,
            subject=f"☕ {briefing.subject} ({edition_date})",
            html_body=html_body,
            plain_fallback=plain,
            attachment_mp3=mp3_path if (args.attach_mp3 and mp3_path.exists()) else None,
        )


if __name__ == "__main__":
    main()
