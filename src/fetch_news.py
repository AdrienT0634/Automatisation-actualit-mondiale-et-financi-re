#!/usr/bin/env python3
"""Collecte les actualités de la veille (France, Monde) et les données boursières."""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from typing import Any
import zoneinfo

import feedparser
import yfinance as yf

PARIS_TZ = zoneinfo.ZoneInfo("Europe/Paris")

NEWS_FEEDS: dict[str, list[tuple[str, str]]] = {
    "france": [
        ("Franceinfo - France", "https://www.francetvinfo.fr/france.rss"),
        ("Franceinfo - Économie", "https://www.francetvinfo.fr/economie.rss"),
        ("Le Monde - Une", "https://www.lemonde.fr/rss/une.xml"),
        ("France 24 - France", "https://www.france24.com/fr/france/rss"),
    ],
    "monde": [
        ("France 24 - Monde", "https://www.france24.com/fr/rss"),
        ("RFI - Monde", "https://www.rfi.fr/fr/rss"),
        ("Le Monde - International", "https://www.lemonde.fr/international/rss_full.xml"),
        ("BBC World", "https://feeds.bbci.co.uk/news/world/rss.xml"),
    ],
    "bourse": [
        ("Boursorama / Reuters Éco", "https://www.boursorama.com/rss/actualites-economie.xml"),
        ("Le Monde - Économie", "https://www.lemonde.fr/economie/rss_full.xml"),
        ("Yahoo Finance Top", "https://finance.yahoo.com/news/rssindex"),
    ],
}

MARKET_TICKERS: list[tuple[str, str, str]] = [
    ("CAC 40 (Paris)", "^FCHI", "pts"),
    ("Euro Stoxx 50", "^STOXX50E", "pts"),
    ("DAX 40 (Francfort)", "^GDAXI", "pts"),
    ("FTSE 100 (Londres)", "^FTSE", "pts"),
    ("S&P 500 (New York)", "^GSPC", "pts"),
    ("Nasdaq Composite", "^IXIC", "pts"),
    ("Dow Jones", "^DJI", "pts"),
    ("Nikkei 225 (Tokyo)", "^N225", "pts"),
    ("EUR / USD", "EURUSD=X", "$"),
    ("Or (Once)", "GC=F", "$"),
    ("Pétrole Brent", "BZ=F", "$"),
    ("Taux US 10 ans", "^TNX", "%"),
    ("Indice VIX (Volatilité)", "^VIX", "pts"),
    ("Bitcoin / USD", "BTC-USD", "$"),
]


@dataclass
class NewsItem:
    category: str
    source: str
    title: str
    summary: str
    link: str
    published: str


@dataclass
class MarketQuote:
    name: str
    symbol: str
    unit: str
    last_price: float | None
    change_pct: float | None
    trend: str
    session_date: str


def fetch_rss_items(max_per_feed: int = 8) -> dict[str, list[NewsItem]]:
    collected: dict[str, list[NewsItem]] = {"france": [], "monde": [], "bourse": []}
    for category, feeds in NEWS_FEEDS.items():
        seen_titles: set[str] = set()
        for source_name, url in feeds:
            try:
                parsed = feedparser.parse(url)
                for entry in parsed.entries[:max_per_feed]:
                    title = (entry.get("title") or "").strip()
                    if not title or title.lower() in seen_titles:
                        continue
                    seen_titles.add(title.lower())
                    summary = (entry.get("summary") or entry.get("description") or "").strip()
                    # Strip naive HTML tags if present
                    if "<" in summary and ">" in summary:
                        from bs4 import BeautifulSoup
                        summary = BeautifulSoup(summary, "html.parser").get_text(" ", strip=True)
                    collected[category].append(
                        NewsItem(
                            category=category,
                            source=source_name,
                            title=title,
                            summary=summary[:500],
                            link=entry.get("link", ""),
                            published=entry.get("published", ""),
                        )
                    )
            except Exception as exc:
                print(f"[WARN] Flux RSS ignoré ({source_name}): {exc}")
    return collected


def fetch_market_quotes() -> list[MarketQuote]:
    quotes: list[MarketQuote] = []
    for name, symbol, unit in MARKET_TICKERS:
        try:
            hist = yf.Ticker(symbol).history(period="5d")
            if hist.empty or len(hist) < 1:
                quotes.append(MarketQuote(name, symbol, unit, None, None, "N/D", "N/D"))
                continue
            last_close = float(hist["Close"].iloc[-1])
            prev_close = float(hist["Close"].iloc[-2]) if len(hist) >= 2 else last_close
            pct = ((last_close - prev_close) / prev_close * 100.0) if prev_close else 0.0
            if pct > 0.05:
                trend = "HAUSSE"
            elif pct < -0.05:
                trend = "BAISSE"
            else:
                trend = "STABLE"
            session_date = str(hist.index[-1].date())
            quotes.append(MarketQuote(name, symbol, unit, last_close, pct, trend, session_date))
        except Exception as exc:
            print(f"[WARN] Cotation indisponible ({symbol}): {exc}")
            quotes.append(MarketQuote(name, symbol, unit, None, None, "N/D", "N/D"))
    return quotes


def collect_daily_context(target_date: dt.date | None = None) -> dict[str, Any]:
    now_paris = dt.datetime.now(PARIS_TZ)
    today = target_date or now_paris.date()
    yesterday = today - dt.timedelta(days=1)
    news = fetch_rss_items()
    markets = fetch_market_quotes()
    return {
        "edition_date": today.isoformat(),
        "yesterday_date": yesterday.isoformat(),
        "generated_at_paris": now_paris.isoformat(),
        "news": {
            cat: [item.__dict__ for item in items]
            for cat, items in news.items()
        },
        "markets": [q.__dict__ for q in markets],
    }


if __name__ == "__main__":
    import json
    ctx = collect_daily_context()
    print(json.dumps(ctx, ensure_ascii=False, indent=2)[:2000])
