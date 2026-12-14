import re
import json
import logging
import time
import requests
import pandas as pd

log = logging.getLogger("march_madness_project")


def scrape(years: list[int], session: requests.Session) -> list[dict]:
    """Fetches and parses bracket matchups for each season year."""
    rows = []
    for year in years:
        log.info("=== Scraping March Madness Games for %s ===", year)
        url = f"https://www.espn.com/mens-college-basketball/bracket/_/season/{year}"

        try:
            response = session.get(url, timeout=15)
            if response.status_code == 429:
                log.error("429 Rate limited on bracket for %s — skipping", year)
                time.sleep(1.5)
                continue
            response.raise_for_status()
        except requests.RequestException as e:
            log.error("Failed to fetch bracket for %s: %s", year, e)
            time.sleep(1.5)
            continue

        match = re.search(r"window\['__espnfitt__'\]\s*=\s*(\{.*?\});\s*</script>", response.text, re.DOTALL)
        if not match:
            log.warning("Could not find __espnfitt__ JSON in bracket page for %s — skipping", year)
            time.sleep(1.5)
            continue

        try:
            data = json.loads(match.group(1))
            matchups = data["page"]["content"]["bracket"]["matchups"]
        except (json.JSONDecodeError, KeyError, TypeError) as e:
            log.error("Failed to parse bracket JSON for %s: %s", year, e)
            time.sleep(1.5)
            continue

        for game_id, matchup in enumerate(matchups, start=1):
            game_id = matchup.get("id") or game_id
            
            team1 = matchup.get("competitorOne") or {}
            t1_id = str(team1.get("id", ""))
            t1_seed =  str(team1.get("seed", ""))
            t1_score = str(team1.get("score", ""))
            
            team2 = matchup.get("competitorTwo") or {}
            t2_id = str(team2.get("id", ""))
            t2_seed = str(team2.get("seed", ""))
            t2_score = str(team2.get("score", ""))
            

            rows.append({
                "Year": year,
                "Game_ID": int(game_id) if str(game_id).isdigit() else game_id,
                "team1_id": int(t1_id),
                "team1": team1.get("name") or team1.get("location"),
                "team1_seed": int(t1_seed) if t1_seed.isdigit() else None,
                "team1_score": int(t1_score) if t1_score.isdigit() else None,
                "team2_id": int(t2_id),
                "team2": team2.get("name") or team2.get("location"),
                "team2_seed": int(t2_seed) if t2_seed.isdigit() else None,
                "team2_score": int(t2_score) if t2_score.isdigit() else None,
            })

        time.sleep(1.5)

    return rows


def scrape_march_madness_matches(session: requests.Session, years: list[int]) -> pd.DataFrame:
    """Extracts one row per matchup with team1, team2, team1score, and team2score."""
    try:
        rows = scrape(years, session)
    finally:
        session.close()

    return pd.DataFrame(rows)
