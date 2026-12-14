from pydantic import BaseModel, ConfigDict, Field

class PlayerGameAverage(BaseModel):
    """What a GOOD game_avg_df row is. Invalid rows are not saved."""
    model_config = ConfigDict(coerce_numbers_to_str=True)

    Year: int = Field(ge=2000, le=2100)
    Team_ID: str = Field(min_length=1)
    Player_ID: str = Field(min_length=1)
    Name: str = Field(min_length=1)
    GP: int = Field(default=0, ge=0)
    MIN: float = Field(default=0.0, ge=0.0)
    PTS: float = Field(default=0.0, ge=0.0)
    REB: float = Field(default=0.0, ge=0.0)
    OR: float = Field(default=0.0, ge=0.0)
    DR: float = Field(default=0.0, ge=0.0)
    AST: float = Field(default=0.0, ge=0.0)
    TO: float = Field(default=0.0, ge=0.0)
    STL: float = Field(default=0.0, ge=0.0)
    BLK: float = Field(default=0.0, ge=0.0)
    FGM: float = Field(default=0.0, ge=0.0)
    FGA: float = Field(default=0.0, ge=0.0)
    FG_PCT: float = Field(default=0.0, ge=0.0, le=100.0, alias="FG%")
    ThreePM: float = Field(default=0.0, ge=0.0, alias="3PM")
    ThreePA: float = Field(default=0.0, ge=0.0, alias="3PA")
    ThreeP_PCT: float = Field(default=0.0, ge=0.0, le=100.0, alias="3P%")
    FTM: float = Field(default=0.0, ge=0.0)
    FTA: float = Field(default=0.0, ge=0.0)
    FT_PCT: float = Field(default=0.0, ge=0.0, le=100.0, alias="FT%")
