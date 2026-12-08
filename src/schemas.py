from pydantic import BaseModel

class Producer(BaseModel):
    id: int | None = None
    name: str

class ProducerWinner(Producer):
    year: int
    is_winner: bool

class Nomination(BaseModel):
    id: int | None = None
    title: str
    studios: str
    year: int
    is_winner: bool

class NominationProducer(BaseModel):
    nomination_id: int
    producer_id: int

class Interval(BaseModel):
    producer: str
    interval: int
    previousWin: int
    followingWin: int

class IntervalWinners(BaseModel):
    min: list[Interval]
    max: list[Interval]