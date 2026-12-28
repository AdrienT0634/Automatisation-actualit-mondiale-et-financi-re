#!/usr/bin/env python3
"""Met à jour le flux RSS Podcast (compatible YouTube Music / YouTube Studio) et la page web."""

from __future__ import annotations

import datetime as dt
import email.utils
import html
import json
from pathlib import Path
import xml.etree.ElementTree as ET
import zoneinfo

PARIS_TZ = zoneinfo.ZoneInfo("Europe/Paris")

PODCAST_TITLE = "La Matinale Éco & Monde"
PODCAST_AUTHOR = "La Matinale Automatisée"
PODCAST_DESCRIPTION = (
    "Chaque matin à 7h, votre briefing audio de 8 minutes en français : "
    "l'essentiel de l'actualité en France et dans le monde de la veille, "
    "les tendances des marchés boursiers et les principaux indicateurs à surveiller."
)


def format_duration(seconds: float) -> str:
    total = max(1, int(round(seconds)))
    mins, secs = divmod(total, 60)
    hours, mins = divmod(mins, 60)
    if hours:
        return f"{hours:02d}:{mins:02d}:{secs:02d}"
    return f"{mins:02d}:{secs:02d}"


def load_episodes_index(index_json: Path) -> list[dict]:
    if index_json.exists():
        return json.loads(index_json.read_text(encoding="utf-8"))
    return []


def save_episodes_index(index_json: Path, episodes: list[dict]) -> None:
    index_json.parent.mkdir(parents=True, exist_ok=True)
    index_json.write_text(json.dumps(episodes, ensure_ascii=False, indent=2), encoding="utf-8")


def register_episode(
    docs_dir: Path,
    base_url: str,
    edition_date: str,
    title: str,
    summary: str,
    mp3_filename: str,
    mp3_size_bytes: int,
    duration_sec: float,
    owner_email: str,
) -> Path:
    base_url = base_url.rstrip("/")
    index_json = docs_dir / "episodes.json"
    episodes = [ep for ep in load_episodes_index(index_json) if ep["edition_date"] != edition_date]

    pub_dt = dt.datetime.now(PARIS_TZ)
    episodes.insert(
        0,
        {
            "edition_date": edition_date,
            "guid": f"matinale-{edition_date}",
            "title": title,
            "summary": summary,
            "mp3_url": f"{base_url}/episodes/{mp3_filename}",
            "mp3_filename": mp3_filename,
            "size_bytes": mp3_size_bytes,
            "duration_sec": round(duration_sec, 1),
            "duration_str": format_duration(duration_sec),
            "pub_rfc2822": email.utils.format_datetime(pub_dt),
        },
    )
    episodes = episodes[:60]
    save_episodes_index(index_json, episodes)

    feed_path = docs_dir / "feed.xml"
    write_rss_feed(feed_path, base_url, episodes, owner_email)
    write_web_player(docs_dir / "index.html", base_url, episodes)
    return feed_path


def write_rss_feed(feed_path: Path, base_url: str, episodes: list[dict], owner_email: str) -> None:
    itunes_ns = "http://www.itunes.com/dtds/podcast-1.0.dtd"
    atom_ns = "http://www.w3.org/2005/Atom"
    ET.register_namespace("itunes", itunes_ns)
    ET.register_namespace("atom", atom_ns)

    rss = ET.Element("rss", {"version": "2.0"})
    channel = ET.SubElement(rss, "channel")

    ET.SubElement(channel, "title").text = PODCAST_TITLE
    ET.SubElement(channel, "link").text = base_url
    ET.SubElement(channel, "language").text = "fr-fr"
    ET.SubElement(channel, "description").text = PODCAST_DESCRIPTION
    ET.SubElement(channel, f"{{{atom_ns}}}link", {
        "href": f"{base_url}/feed.xml",
        "rel": "self",
        "type": "application/rss+xml",
    })
    ET.SubElement(channel, f"{{{itunes_ns}}}author").text = PODCAST_AUTHOR
    ET.SubElement(channel, f"{{{itunes_ns}}}explicit").text = "false"
    ET.SubElement(channel, f"{{{itunes_ns}}}type").text = "episodic"
    ET.SubElement(channel, f"{{{itunes_ns}}}image", {"href": f"{base_url}/cover.png"})

    owner = ET.SubElement(channel, f"{{{itunes_ns}}}owner")
    ET.SubElement(owner, f"{{{itunes_ns}}}name").text = PODCAST_AUTHOR
    ET.SubElement(owner, f"{{{itunes_ns}}}email").text = owner_email

    cat = ET.SubElement(channel, f"{{{itunes_ns}}}category", {"text": "News"})
    ET.SubElement(cat, f"{{{itunes_ns}}}category", {"text": "Daily News"})
    cat_biz = ET.SubElement(channel, f"{{{itunes_ns}}}category", {"text": "Business"})
    ET.SubElement(cat_biz, f"{{{itunes_ns}}}category", {"text": "Investing"})

    image = ET.SubElement(channel, "image")
    ET.SubElement(image, "url").text = f"{base_url}/cover.png"
    ET.SubElement(image, "title").text = PODCAST_TITLE
    ET.SubElement(image, "link").text = base_url

    for ep in episodes:
        item = ET.SubElement(channel, "item")
        ET.SubElement(item, "title").text = ep["title"]
        ET.SubElement(item, "description").text = ep["summary"]
        ET.SubElement(item, "pubDate").text = ep["pub_rfc2822"]
        guid = ET.SubElement(item, "guid", {"isPermaLink": "false"})
        guid.text = ep["guid"]
        ET.SubElement(item, "enclosure", {
            "url": ep["mp3_url"],
            "length": str(ep["size_bytes"]),
            "type": "audio/mpeg",
        })
        ET.SubElement(item, f"{{{itunes_ns}}}duration").text = ep["duration_str"]
        ET.SubElement(item, f"{{{itunes_ns}}}explicit").text = "false"
        ET.SubElement(item, f"{{{itunes_ns}}}summary").text = ep["summary"]

    tree = ET.ElementTree(rss)
    ET.indent(tree, space="  ")
    feed_path.parent.mkdir(parents=True, exist_ok=True)
    tree.write(feed_path, encoding="utf-8", xml_declaration=True)


def write_web_player(index_path: Path, base_url: str, episodes: list[dict]) -> None:
    cards: list[str] = []
    for ep in episodes:
        cards.append(
            '<article class="ep">'
            f'<div class="meta">{html.escape(ep["edition_date"])} &bull; {html.escape(ep["duration_str"])}</div>'
            f'<h2>{html.escape(ep["title"])}</h2>'
            f'<p>{html.escape(ep["summary"])}</p>'
            f'<audio controls preload="none" src="episodes/{html.escape(ep["mp3_filename"])}"></audio>'
            "</article>"
        )

    page = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(PODCAST_TITLE)}</title>
<style>
  body {{ font-family: system-ui, -apple-system, sans-serif; background:#0B132B; color:#F8FAFC; margin:0; padding:32px 16px; }}
  .wrap {{ max-width:760px; margin:0 auto; }}
  header {{ display:flex; gap:20px; align-items:center; margin-bottom:28px; flex-wrap:wrap; }}
  header img {{ width:120px; height:120px; border-radius:14px; border:1px solid #3A506B; }}
  .rss {{ display:inline-block; background:#E0A458; color:#0B132B; padding:8px 14px; border-radius:8px; font-weight:700; text-decoration:none; font-size:14px; }}
  .ep {{ background:#1C2541; border:1px solid #3A506B; border-radius:12px; padding:18px 20px; margin-bottom:16px; }}
  .meta {{ color:#5BC0BE; font-size:13px; font-weight:600; }}
  h2 {{ margin:6px 0 8px; font-size:18px; }}
  p {{ color:#CBD5E1; line-height:1.5; font-size:14px; }}
  audio {{ width:100%; margin-top:10px; }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <img src="cover.png" alt="La Matinale Éco & Monde">
    <div>
      <h1 style="margin:0 0 6px;">{html.escape(PODCAST_TITLE)}</h1>
      <p style="margin:0 0 12px;">{html.escape(PODCAST_DESCRIPTION)}</p>
      <a class="rss" href="feed.xml">Flux RSS Podcast (YouTube Music)</a>
    </div>
  </header>
  {"".join(cards) if cards else "<p>Aucun épisode publié pour le moment.</p>"}
</div>
</body>
</html>"""
    index_path.write_text(page, encoding="utf-8")
