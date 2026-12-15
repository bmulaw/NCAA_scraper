import sys
import requests
import pandas as pd
from db import save
from models import MarchMadnessGames, PlayerGameAverage, PlayerSeasonTotal, Team
from scrapers.players_stat import scrape_players_stats
from scrapers.march_madness import scrape_march_madness_matches
import logging
from pathlib import Path


YEARS = list(range(2018, 2019))
USER_AGENT = "Mozilla/5.0 (compatible; ESILV-Lab-Advanced/1.0; educational use)"
OUTPUT = Path(__file__).parent / "output"
OUTPUT.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)-7s %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(OUTPUT / "pipeline.log", encoding="utf-8"),
    ],
)
log = logging.getLogger("march_madness_project")


def create_session() -> requests.Session:
    """Creates a configured requests.Session with standard headers."""
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT, "Accept-Language": "en-US,en;q=0.9"})
    return session


def get_unique_teams(bracket_df: pd.DataFrame) -> pd.DataFrame:
    """Extracts unique (Year, Team_ID, Team_Name) rows from team1/team2 columns."""
    t1 = bracket_df[["Year", "team1_id", "team1"]].rename(
        columns={"team1_id": "Team_ID", "team1": "Team_Name"}
    )
    t2 = bracket_df[["Year", "team2_id", "team2"]].rename(
        columns={"team2_id": "Team_ID", "team2": "Team_Name"}
    )
    return (
        pd.concat([t1, t2], ignore_index=True)
        .dropna(subset=["Year", "Team_ID", "Team_Name"])
        .drop_duplicates(subset=["Year", "Team_ID"])
        .reset_index(drop=True)
    )


def run(years) -> None:
    """Scrapes March Madness games and player stats for YEARS and stores them in MongoDB."""
    # I need to remove 2020 from years because there was no March Madness (COVID-19)
    years = sorted({y for y in years if isinstance(y, int) and 2000 <= y <= 2026 and y != 2020})
    if not years:
        log.error("No valid years in range 2000-2026 (excluding 2020)")
        return

    years_str = ", ".join(str(y) for y in years)
    bracket_df = scrape_march_madness_matches(session=create_session(), years=years)
    save(
        bracket_df, 
        collection_name="march_madness_games", 
        model_class=MarchMadnessGames,
        key_fields=["Year", "Game_ID"],
    )

    unique_teams = get_unique_teams(bracket_df)
    if not unique_teams.empty:
        log.info("=== Saving Teams (%s) ===", years_str)
        save(
            unique_teams,
            collection_name="teams",
            model_class=Team,
            key_fields=["Year", "Team_ID"],
        )

    avg_dfs = []
    total_dfs = []

    for year, group in unique_teams.groupby("Year"):
        team_ids = group["Team_ID"].tolist()
        game_avg_df, season_totals_df = scrape_players_stats(
            team_ids=team_ids,
            year=int(year),
            session=create_session(),
        )
        if not game_avg_df.empty:
            avg_dfs.append(game_avg_df)
        if not season_totals_df.empty:
            total_dfs.append(season_totals_df)

    if avg_dfs:
        log.info("=== Saving Players (%s) Game Averages ===", years_str)
        save(
            pd.concat(avg_dfs, ignore_index=True),
            collection_name="player_game_averages",
            model_class=PlayerGameAverage,
            key_fields=["Year", "Team_ID", "Name"],
        )

    if total_dfs:
        log.info("=== Saving Players (%s) Season Stats ===", years_str)
        save(
            pd.concat(total_dfs, ignore_index=True),
            collection_name="player_season_totals",
            model_class=PlayerSeasonTotal,
            key_fields=["Year", "Team_ID", "Name"],
        )

    log.info("=== Pipeline Complete ===")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        years = [int(arg) for arg in sys.argv[1:]] 
        run(years)
