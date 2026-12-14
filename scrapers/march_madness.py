import json
import re
import time
import requests
import pandas as pd

USER_AGENT = "Mozilla/5.0 (compatible; ESILV-Lab-Advanced/1.0; educational use)"
YEARS = ["2025", "2026"]

def get_march_madness_teams() -> pd.DataFrame:
    """Extracts one row per matchup with team1, team2, team1score, and team2score."""
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT, "Accept-Language": "en-US,en;q=0.9"})

    rows = []
    try:
        for year in YEARS:
            url = f"https://www.espn.com/mens-college-basketball/bracket/_/season/{year}"
            response = session.get(url, timeout=15)
            response.raise_for_status()

            match = re.search(r"window\['__espnfitt__'\]\s*=\s*(\{.*?\});\s*</script>", response.text, re.DOTALL)
            if not match:
                continue

            data = json.loads(match.group(1))
            matchups = data["page"]["content"]["bracket"]["matchups"]

            for game_idx, matchup in enumerate(matchups, start=1):
                c1 = matchup.get("competitorOne") or {}
                c2 = matchup.get("competitorTwo") or {}

                id1, id2 = str(c1.get("id", "")), str(c2.get("id", ""))
                if not (id1.isdigit() and id2.isdigit()):
                    continue

                s1, s2 = str(c1.get("seed", "")), str(c2.get("seed", ""))
                sc1, sc2 = str(c1.get("score", "")), str(c2.get("score", ""))
                game_id = matchup.get("id") or game_idx

                rows.append({
                    "Year": year,
                    "Game_ID": int(game_id) if str(game_id).isdigit() else game_idx,
                    "team1_id": int(id1),
                    "team1": c1.get("name") or c1.get("location"),
                    "team1_seed": int(s1) if s1.isdigit() else None,
                    "team1score": int(sc1) if sc1.isdigit() else None,
                    "team2_id": int(id2),
                    "team2": c2.get("name") or c2.get("location"),
                    "team2_seed": int(s2) if s2.isdigit() else None,
                    "team2score": int(sc2) if sc2.isdigit() else None,
                })

            time.sleep(1.5)
    finally:
        session.close()

    df = pd.DataFrame(rows)
    print(df.to_string(index=False))
    return df


get_march_madness_teams()
