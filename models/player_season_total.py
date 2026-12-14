from pydantic import BaseModel, ConfigDict, Field

class PlayerSeasonTotal(BaseModel):
    """What a GOOD season_totals row is."""
    model_config = ConfigDict(coerce_numbers_to_str=True)

    Year: int = Field(ge=2000, le=2100)
    Team_ID: str = Field(min_length=1)
    Player_ID: str = Field(min_length=1)
    Name: str = Field(min_length=1)
    GP: int = Field(default=0, ge=0)
    PTS: int = Field(default=0, ge=0)
    REB: int = Field(default=0, ge=0)
    OR: int = Field(default=0, ge=0)
    DR: int = Field(default=0, ge=0)
    AST: int = Field(default=0, ge=0)
    TO: int = Field(default=0, ge=0)
    STL: int = Field(default=0, ge=0)
    BLK: int = Field(default=0, ge=0)
    FGM: int = Field(default=0, ge=0)
    FGA: int = Field(default=0, ge=0)
    ThreePM: int = Field(default=0, ge=0, alias="3PM")
    ThreePA: int = Field(default=0, ge=0, alias="3PA")
    FTM: int = Field(default=0, ge=0)
    FTA: int = Field(default=0, ge=0)
