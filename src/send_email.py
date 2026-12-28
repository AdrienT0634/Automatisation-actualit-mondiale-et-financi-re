#!/usr/bin/env python3
"""Envoie le briefing matinal HTML via Gmail SMTP (avec mot de passe d'application)."""

from __future__ import annotations

from email.message import EmailMessage
import os
from pathlib import Path
import smtplib


def send_briefing_email(
    recipient: str,
    subject: str,
    html_body: str,
    plain_fallback: str,
    attachment_mp3: Path | None = None,
) -> None:
    sender = os.environ.get("GMAIL_SENDER") or recipient
    app_password = os.environ.get("GMAIL_APP_PASSWORD")
    if not app_password:
        raise RuntimeError(
            "GMAIL_APP_PASSWORD manquant. Créez un mot de passe d'application Google "
            "(Compte Google > Sécurité > Validation en 2 étapes > Mots de passe d'application)."
        )

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = f"La Matinale Éco & Monde <{sender}>"
    msg["To"] = recipient
    msg.set_content(plain_fallback)
    msg.add_alternative(html_body, subtype="html")

    if attachment_mp3 and attachment_mp3.exists():
        # Gmail accepte jusqu'à 25 Mo ; un MP3 de 8 min à 128 kbps pèse ~7.5 Mo.
        if attachment_mp3.stat().st_size <= 20 * 1024 * 1024:
            msg.add_attachment(
                attachment_mp3.read_bytes(),
                maintype="audio",
                subtype="mpeg",
                filename=attachment_mp3.name,
            )

    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30) as smtp:
        smtp.login(sender, app_password)
        smtp.send_message(msg)
    print(f"E-mail envoyé à {recipient} : {subject}")
