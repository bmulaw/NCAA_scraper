import time
import requests
import pandas as pd
from bs4 import BeautifulSoup

ESPN_URL = "https://www.espn.com/mens-college-basketball/team/stats/_/id/41"
USER_AGENT = "Mozilla/5.0 (compatible; ESILV-Lab-Advanced/1.0; educational use)"

session = requests.Session()
session.headers.update({"User-Agent": USER_AGENT, "Accept-Language": "en-US,en;q=0.9"})

def parse_table_pair(name_table, stats_table) -> pd.DataFrame:
    headers = [th.get_text(strip=True) for th in stats_table.select("thead th")]
    
    players = []
    for row in name_table.select("tbody tr"):
        link = row.find("a", class_="AnchorLink")
        pos_span = row.find("span", class_="font10")

        if link:
            players.append({
                "Name": link.get_text(strip=True),
                "Pos": pos_span.get_text(strip=True) if pos_span else None,
                "Player_ID": link["data-player-uid"].split(":")[-1],
                "URL": link["href"],
            })
        else:
            players.append({
                "Name": row.get_text(strip=True),
                "Pos": None,
                "Player_ID": None,
                "URL": None,
            })

    stat_rows = []
    for row in stats_table.select("tbody tr"):
        cells = []
        for td in row.select("td"):
            cells.append(td.get_text(strip=True))
        stat_rows.append(cells)
    df = pd.concat([pd.DataFrame(players), pd.DataFrame(stat_rows, columns=headers)], axis=1)

    for col in headers:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    return df

def get_players_stats():
    try:
        team_ids = [41, 130, 150]  # e.g., UConn (41), Michigan (130), Duke (150)
        for team_id in team_ids:
            url = f"https://www.espn.com/mens-college-basketball/team/stats/_/id/{team_id}"
            response = session.get(url, timeout=15)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, "html.parser")
            tables = soup.find_all("table", class_="Table")

            game_avg_df = parse_table_pair(tables[0], tables[1])
            season_totals_df = parse_table_pair(tables[2], tables[3])

            print(f"\n=== {soup.title.get_text(strip=True)} ===")
            print("--- Game Averages ---")
            print(game_avg_df.to_string(index=False))

            print("\n--- Season Totals ---")
            print(season_totals_df.to_string(index=False))

            time.sleep(1.5)  # Polite delay between requests
    finally:
        session.close()

get_players_stats()