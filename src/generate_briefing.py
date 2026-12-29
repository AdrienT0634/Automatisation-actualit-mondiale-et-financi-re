#!/usr/bin/env python3
"""Synthétise la matinale (8 min de lecture) et le script podcast en français via Gemini."""

from __future__ import annotations

import html
import json
import os
import re
from typing import Any

from pydantic import BaseModel, Field


class BriefingOutput(BaseModel):
    subject: str = Field(description="Objet concis et accrocheur de l'e-mail du matin")
    preheader: str = Field(description="Phrase d'accroche courte pour la boîte de réception")
    executive_summary: str = Field(description="Synthèse rapide en 3-4 phrases des faits marquants")
    world_news_markdown: str = Field(
        description="Section Actualités Mondiales de la veille (~550-650 mots), structurée avec sous-titres et faits vérifiés"
    )
    france_news_markdown: str = Field(
        description="Section Actualités en France de la veille (~500-600 mots), structurée avec sous-titres"
    )
    markets_trend_summary: str = Field(
        description="Analyse boursière de la veille (~450-550 mots) détaillant la tendance à la hausse ou à la baisse, les moteurs sectoriels et les valeurs phares"
    )
    forward_indicators_markdown: str = Field(
        description="Principaux indicateurs et perspectives probables des marchés (~250-350 mots : taux Fed/BCE, inflation, devises, matières premières, rendez-vous macro)"
    )
    podcast_script: str = Field(
        description=(
            "Script complet du podcast en français (~1250-1400 mots, soit ~8 minutes à l'oral) "
            "alternant deux présentateurs (Claire: et Thomas:) avec un ton radio naturel, fluide, "
            "sans markdown ni symboles non prononçables."
        )
    )
    episode_summary: str = Field(description="Description courte (2-3 phrases) de l'épisode pour YouTube Music / RSS")


SYSTEM_PROMPT = """Tu es rédacteur en chef d'une matinale d'information économique et générale de référence en français.
Objectif strict :
1. Produire un briefing écrit d'exactement ~8 minutes de lecture (entre 1 700 et 2 000 mots au total sur les sections écrites).
2. Couvrir fidèlement l'actualité de la VEILLE (Monde et France) à partir des sources fournies, sans rien inventer.
3. Couvrir l'actualité boursière de la veille en indiquant clairement la tendance (À LA HAUSSE / À LA BAISSE / MITIGÉE), les variations des grands indices (CAC 40, Euro Stoxx 50, DAX, S&P 500, Nasdaq, Dow Jones, Nikkei), et les principaux indicateurs avancés d'évolution probable des marchés (taux directeurs Fed/BCE, rendements obligataires, inflation, pétrole, or, EUR/USD, VIX, calendrier macro de la semaine).
4. Écrire un script podcast fluide en français de 1 250 à 1 400 mots (~8 minutes à l'oral) avec deux voix :
   Chaque ligne de dialogue DOIT commencer exactement par `Claire:` ou `Thomas:`.
   Dans le script podcast, écris tous les nombres et pourcentages de manière naturelle pour la synthèse vocale (ex. « plus zéro virgule sept pour cent », « huit mille trois cent quatre-vingts points ») et n'utilise aucun caractère markdown (*, #, `).
"""


def generate_with_gemini(context: dict[str, Any], model: str = "gemini-helium") -> BriefingOutput:
    import time
    from google import genai

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY manquant dans les variables d'environnement.")

    client = genai.Client(api_key=api_key, http_options={"timeout": 120_000})
    prompt = (
        f"Voici les données collectées pour l'édition du {context['edition_date']} "
        f"(actualités de la veille : {context['yesterday_date']}).\n\n"
        f"Données JSON :\n{json.dumps(context, ensure_ascii=False, indent=2)}"
    )

    fallback_models = [
        "gemini-helium",
        "gemini-4-hydrogen",
        "gemini-3.5-flash-lite",
        "gemini-3.1-flash-lite",
    ]
    candidate_models = [model] + [m for m in fallback_models if m != model]
    last_error: Exception | None = None

    for attempt in range(1, 3):
        for candidate_model in candidate_models:
            try:
                print(f"    -> Tentative Gemini ({candidate_model}, passe {attempt}/2)...")
                interaction = client.interactions.create(
                    model=candidate_model,
                    system_instruction=SYSTEM_PROMPT,
                    input=prompt,
                    generation_config={"temperature": 0.3},
                    response_format={
                        "type": "text",
                        "mime_type": "application/json",
                        "schema": BriefingOutput.model_json_schema(),
                    },
                    store=False,
                )
                if not interaction.output_text:
                    raise RuntimeError(f"Réponse vide de Gemini ({candidate_model}).")
                briefing = BriefingOutput.model_validate_json(interaction.output_text)
                print(f"    ✓ Briefing généré avec {candidate_model}")
                return briefing
            except Exception as exc:
                last_error = exc
                print(f"    ⚠️ Échec sur {candidate_model} : {exc}")
        if attempt == 1:
            print("    ⏳ Pause de 15s avant une seconde tentative sur la liste des modèles...")
            time.sleep(15)

    raise RuntimeError(f"Tous les modèles Gemini ont échoué : {last_error}") from last_error

def md_to_simple_html(text: str) -> str:
    """Convertit un sous-ensemble propre de Markdown en HTML compatible Gmail (CSS inline)."""
    lines = text.strip().splitlines()
    out: list[str] = []
    in_list = False

    def format_inline(s: str) -> str:
        escaped = html.escape(s)
        escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
        escaped = re.sub(r"\*(.+?)\*", r"<em>\1</em>", escaped)
        return escaped

    for raw in lines:
        line = raw.strip()
        if not line:
            if in_list:
                out.append("</ul>")
                in_list = False
            continue
        if line.startswith("### "):
            if in_list:
                out.append("</ul>")
                in_list = False
            out.append(
                f'<h3 style="margin:20px 0 8px;font-size:16px;color:#0F172A;border-left:3px solid #E0A458;padding-left:10px;">'
                f"{format_inline(line[4:])}</h3>"
            )
        elif line.startswith("## "):
            if in_list:
                out.append("</ul>")
                in_list = False
            out.append(
                f'<h2 style="margin:24px 0 10px;font-size:19px;color:#0B132B;">{format_inline(line[3:])}</h2>'
            )
        elif line.startswith("- ") or line.startswith("* "):
            if not in_list:
                out.append('<ul style="margin:8px 0 14px;padding-left:20px;color:#1E293B;">')
                in_list = True
            out.append(f'<li style="margin-bottom:7px;line-height:1.6;">{format_inline(line[2:])}</li>')
        else:
            if in_list:
                out.append("</ul>")
                in_list = False
            out.append(f'<p style="margin:0 0 12px;line-height:1.65;color:#1E293B;">{format_inline(line)}</p>')

    if in_list:
        out.append("</ul>")
    return "\n".join(out)


def count_words(briefing: BriefingOutput) -> int:
    text = " ".join(
        [
            briefing.executive_summary,
            briefing.world_news_markdown,
            briefing.france_news_markdown,
            briefing.markets_trend_summary,
            briefing.forward_indicators_markdown,
        ]
    )
    return len(re.findall(r"\b[\wÀ-ÿ'-]+\b", text))


def render_html_email(
    briefing: BriefingOutput,
    markets: list[dict[str, Any]],
    edition_date: str,
    podcast_url: str | None = None,
    youtube_music_url: str | None = None,
) -> str:
    word_count = count_words(briefing)
    read_minutes = max(1, round(word_count / 225))

    rows_html: list[str] = []
    for q in markets:
        price = q.get("last_price")
        pct = q.get("change_pct")
        trend = q.get("trend", "N/D")
        unit = q.get("unit", "")
        price_str = f"{price:,.2f} {unit}".replace(",", " ").replace(".", ",") if price is not None else "N/D"
        if pct is not None:
            sign = "+" if pct > 0 else ""
            pct_str = f"{sign}{pct:.2f}%".replace(".", ",")
        else:
            pct_str = "N/D"

        if trend == "HAUSSE":
            badge_bg, badge_fg, arrow = "#DCFCE7", "#166534", "▲"
        elif trend == "BAISSE":
            badge_bg, badge_fg, arrow = "#FEE2E2", "#991B1B", "▼"
        else:
            badge_bg, badge_fg, arrow = "#F1F5F9", "#475569", "•"

        rows_html.append(
            "<tr>"
            f'<td style="padding:9px 10px;border-bottom:1px solid #E2E8F0;font-weight:600;color:#0F172A;font-size:13px;">{html.escape(q["name"])}</td>'
            f'<td style="padding:9px 10px;border-bottom:1px solid #E2E8F0;text-align:right;color:#334155;font-size:13px;white-space:nowrap;">{price_str}</td>'
            f'<td style="padding:9px 10px;border-bottom:1px solid #E2E8F0;text-align:right;white-space:nowrap;">'
            f'<span style="display:inline-block;padding:3px 8px;border-radius:999px;background:{badge_bg};color:{badge_fg};font-weight:700;font-size:12px;">'
            f"{arrow} {pct_str}</span></td>"
            "</tr>"
        )

    cta_buttons: list[str] = []
    if youtube_music_url:
        cta_buttons.append(
            f'<a href="{html.escape(youtube_music_url)}" '
            'style="display:inline-block;background:#FF0000;color:#FFFFFF;text-decoration:none;font-weight:700;font-size:14px;padding:11px 18px;border-radius:8px;margin:4px 8px 4px 0;">'
            "▶ Écouter sur YouTube Music</a>"
        )
    if podcast_url:
        cta_buttons.append(
            f'<a href="{html.escape(podcast_url)}" '
            'style="display:inline-block;background:#1C2541;color:#FFFFFF;text-decoration:none;font-weight:700;font-size:14px;padding:11px 18px;border-radius:8px;margin:4px 0;">'
            "🎧 Télécharger l'épisode MP3</a>"
        )
    podcast_banner = ""
    if cta_buttons:
        podcast_banner = (
            '<div style="background:#F8FAFC;border:1px solid #E2E8F0;border-radius:10px;padding:16px 18px;margin:18px 0;">'
            '<div style="font-size:14px;font-weight:700;color:#0B132B;margin-bottom:6px;">🎙️ Version Podcast en français (~8 min)</div>'
            f'<div style="font-size:13px;color:#475569;margin-bottom:10px;">{html.escape(briefing.episode_summary)}</div>'
            + "".join(cta_buttons)
            + "</div>"
        )

    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(briefing.subject)}</title>
</head>
<body style="margin:0;padding:0;background:#F1F5F9;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;color:#1E293B;">
  <div style="display:none;max-height:0;overflow:hidden;opacity:0;">{html.escape(briefing.preheader)}</div>
  <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="background:#F1F5F9;padding:24px 12px;">
    <tr>
      <td align="center">
        <table role="presentation" width="680" cellspacing="0" cellpadding="0" style="max-width:680px;width:100%;background:#FFFFFF;border-radius:14px;overflow:hidden;box-shadow:0 4px 18px rgba(15,23,42,0.08);">
          <tr>
            <td style="background:#0B132B;padding:28px 30px;color:#FFFFFF;">
              <div style="font-size:12px;letter-spacing:1.4px;text-transform:uppercase;color:#E0A458;font-weight:700;">La Matinale Éco &amp; Monde • {html.escape(edition_date)}</div>
              <h1 style="margin:8px 0 8px;font-size:24px;line-height:1.25;color:#FFFFFF;">{html.escape(briefing.subject)}</h1>
              <div style="font-size:13px;color:#CBD5E1;">⏱️ Temps de lecture estimé : <strong>{read_minutes} minutes</strong> ({word_count} mots) &nbsp;|&nbsp; 🎙️ Édition audio française incluse</div>
            </td>
          </tr>
          <tr>
            <td style="padding:24px 30px;">
              <div style="background:#FFFBEB;border-left:4px solid #E0A458;padding:14px 16px;border-radius:6px;margin-bottom:18px;">
                <div style="font-size:12px;font-weight:700;text-transform:uppercase;color:#92400E;margin-bottom:4px;">À retenir ce matin</div>
                <p style="margin:0;font-size:14px;line-height:1.6;color:#1E293B;">{html.escape(briefing.executive_summary)}</p>
              </div>
              {podcast_banner}

              <h2 style="margin:26px 0 12px;font-size:20px;color:#0B132B;border-bottom:2px solid #E2E8F0;padding-bottom:6px;">🌍 Actualités mondiales de la veille</h2>
              {md_to_simple_html(briefing.world_news_markdown)}

              <h2 style="margin:28px 0 12px;font-size:20px;color:#0B132B;border-bottom:2px solid #E2E8F0;padding-bottom:6px;">🇫🇷 Actualités en France</h2>
              {md_to_simple_html(briefing.france_news_markdown)}

              <h2 style="margin:28px 0 12px;font-size:20px;color:#0B132B;border-bottom:2px solid #E2E8F0;padding-bottom:6px;">📈 Bourse : tendances &amp; clôture des marchés</h2>
              <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="border-collapse:collapse;margin:12px 0 18px;border:1px solid #E2E8F0;border-radius:8px;">
                <thead>
                  <tr style="background:#F8FAFC;">
                    <th style="padding:9px 10px;text-align:left;font-size:12px;text-transform:uppercase;color:#64748B;border-bottom:1px solid #E2E8F0;">Indice / Actif</th>
                    <th style="padding:9px 10px;text-align:right;font-size:12px;text-transform:uppercase;color:#64748B;border-bottom:1px solid #E2E8F0;">Dernier niveau</th>
                    <th style="padding:9px 10px;text-align:right;font-size:12px;text-transform:uppercase;color:#64748B;border-bottom:1px solid #E2E8F0;">Tendance</th>
                  </tr>
                </thead>
                <tbody>
                  {"".join(rows_html)}
                </tbody>
              </table>
              {md_to_simple_html(briefing.markets_trend_summary)}

              <h2 style="margin:28px 0 12px;font-size:20px;color:#0B132B;border-bottom:2px solid #E2E8F0;padding-bottom:6px;">🧭 Indicateurs &amp; perspectives probables</h2>
              {md_to_simple_html(briefing.forward_indicators_markdown)}
            </td>
          </tr>
          <tr>
            <td style="background:#F8FAFC;padding:18px 30px;border-top:1px solid #E2E8F0;font-size:12px;color:#64748B;line-height:1.5;">
              Bulletin généré automatiquement pour votre lecture matinale et votre podcast YouTube Music. Les données financières sont fournies à titre informatif et ne constituent pas un conseil en investissement.
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>"""
