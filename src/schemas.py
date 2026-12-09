from pydantic import BaseModel

class Interval(BaseModel):
    producer: str
    interval: int
    previousWin: int
    followingWin: int

class IntervalWinners(BaseModel):
    min: list[Interval]
    max: list[Interval]