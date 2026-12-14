import logging
import time
import requests
import pandas as pd
from bs4 import BeautifulSoup

log = logging.getLogger("march_madness_project")


def parse_table_pair(name_table, stats_table) -> pd.DataFrame:
    """Combines an ESPN player-name table and its paired numeric stats table into a DataFrame."""
    headers = [th.get_text(strip=True) for th in stats_table.select("thead th")]
    name_rows = name_table.select("tbody tr")
    stat_rows = stats_table.select("tbody tr")

    players = []
    player_stats = []
    for i in range(len(name_rows)):
        player = name_rows[i].find("a", class_="AnchorLink")
        if not player: continue
        position = name_rows[i].find("span", class_="font10")

        stats_data = [td.get_text(strip=True) for td in stat_rows[i].select("td")]
        # skipping players with stats missing/mismatching
        if len(stats_data) != len(headers): continue

        player_id = player.get("data-player-uid", "")
        players.append({
            "Name": player.get_text(strip=True),
            "Pos": position.get_text(strip=True) if position else None,
            "Player_ID": player_id.split(":")[-1] if player_id else None,
            "URL": player.get("href") or None,
        })
        player_stats.append(stats_data)

    df = pd.concat([pd.DataFrame(players), pd.DataFrame(player_stats, columns=headers)], axis=1)
    for col in headers:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def scrape(team_ids: list[int], session: requests.Session, year: int):
    all_game_avgs = []
    all_season_totals = []

    for team_id in team_ids:
        url = f"https://www.espn.com/mens-college-basketball/team/stats/_/id/{team_id}/season/{year}"
        try:
            response = session.get(url, timeout=15)
            if response.status_code == 429:
                log.error("429 Rate limited on team %s (%s) — skipping", team_id, year)
                time.sleep(1.5)
                continue
            response.raise_for_status()
        except requests.RequestException as e:
            log.error("Failed to fetch team %s (%s): %s", team_id, year, e)
            time.sleep(1.5)
            continue

        soup = BeautifulSoup(response.text, "html.parser")
        tables = soup.find_all("table", class_="Table")

        if len(tables) < 4:
            log.warning("Expected 4 tables for team %s (%s), got %d — skipping", team_id, year, len(tables))
            time.sleep(1.5)
            continue

        try:
            game_avg_df = parse_table_pair(tables[0], tables[1])
            season_totals_df = parse_table_pair(tables[2], tables[3])
        except Exception as e:
            log.error("Failed to parse tables for team %s (%s): %s", team_id, year, e)
            time.sleep(1.5)
            continue

        game_avg_df.insert(0, "Year", year)
        game_avg_df.insert(1, "Team_ID", team_id)
        season_totals_df.insert(0, "Year", year)
        season_totals_df.insert(1, "Team_ID", team_id)

        all_game_avgs.append(game_avg_df)
        all_season_totals.append(season_totals_df)

        time.sleep(1.5)

    return all_game_avgs, all_season_totals


def scrape_players_stats(team_ids: list[int], year: int, session: requests.Session):
    """Scrapes player game averages and season totals for the given team IDs and season year."""
    valid_team_ids = [tid for tid in team_ids if tid and tid > 0]

    try:
        if not valid_team_ids:
            log.warning("No valid team IDs provided for %s — skipping", year)
            return pd.DataFrame(), pd.DataFrame()

        log.info("=== Scraping Players Stats for %s (%d teams) ===", year, len(valid_team_ids))
        all_game_avgs, all_season_totals = scrape(valid_team_ids, session, year)
    finally:
        session.close()

    avg_df = pd.concat(all_game_avgs, ignore_index=True) if all_game_avgs else pd.DataFrame()
    totals_df = pd.concat(all_season_totals, ignore_index=True) if all_season_totals else pd.DataFrame()
    return avg_df, totals_df