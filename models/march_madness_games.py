from pydantic import BaseModel, ConfigDict, Field

class MarchMadnessGames(BaseModel):
    """What a GOOD brackets row is. Invalid rows are not saved."""
    model_config = ConfigDict(coerce_numbers_to_str=True)

    Year: int = Field(ge=2000, le=2100)
    Game_ID: str = Field(min_length=1)
    team1_id: str = Field(min_length=1)
    team2_id: str = Field(min_length=1)
    team1: str = Field(min_length=1)
    team2: str = Field(min_length=1)
    team1_seed: int = Field(ge=1, le=16)
    team2_seed: int = Field(ge=1, le=16)
    team1_score: int | None = Field(default=None, ge=0)
    team2_score: int | None = Field(default=None, ge=0)
