import time
import requests
import pandas as pd
from bs4 import BeautifulSoup


def get_unique_team_ids(bracket_df: pd.DataFrame) -> pd.DataFrame:
    """Extracts unique (Year, Team_ID) pairs from team1_id and team2_id."""
    t1 = bracket_df[["Year", "team1_id"]].rename(columns={"team1_id": "Team_ID"})
    t2 = bracket_df[["Year", "team2_id"]].rename(columns={"team2_id": "Team_ID"})
    return pd.concat([t1, t2], ignore_index=True).drop_duplicates().reset_index(drop=True)


def parse_table_pair(name_table, stats_table) -> pd.DataFrame:
    """Combines an ESPN player-name table and its paired numeric stats table into a DataFrame."""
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


def get_players_stats(team_ids, year, session: requests.Session):
    """Scrapes player game averages and season totals for the given team IDs and season year."""
    all_game_avgs = []
    all_season_totals = []

    try:
        for team_id in team_ids:
            url = f"https://www.espn.com/mens-college-basketball/team/stats/_/id/{team_id}/season/{year}"
            response = session.get(url, timeout=15)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, "html.parser")
            tables = soup.find_all("table", class_="Table")

            game_avg_df = parse_table_pair(tables[0], tables[1])
            season_totals_df = parse_table_pair(tables[2], tables[3])

            game_avg_df.insert(0, "Year", year)
            game_avg_df.insert(1, "Team_ID", team_id)

            season_totals_df.insert(0, "Year", year)
            season_totals_df.insert(1, "Team_ID", team_id)

            all_game_avgs.append(game_avg_df)
            all_season_totals.append(season_totals_df)

            print(f"\n=== {soup.title.get_text(strip=True)} ===")
            print("--- Game Averages ---")
            print(game_avg_df.to_string(index=False))

            print("\n--- Season Totals ---")
            print(season_totals_df.to_string(index=False))

            time.sleep(1.5)  # Polite delay between requests
    finally:
        session.close()

    return pd.concat(all_game_avgs, ignore_index=True), pd.concat(all_season_totals, ignore_index=True)
