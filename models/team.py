from pydantic import BaseModel, ConfigDict


class Team(BaseModel):
    """Represents a tournament team for a given March Madness season."""
    model_config = ConfigDict(coerce_numbers_to_str=True)

    Year: int
    Team_ID: str
    Team_Name: str
