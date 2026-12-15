from pydantic import BaseModel


class Team(BaseModel):
    Year: int
    Team_ID: str
    Team_Name: str
