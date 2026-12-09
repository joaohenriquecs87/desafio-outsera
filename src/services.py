import logging
from abc import ABC, abstractmethod
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload
from pydantic import BaseModel


logger = logging.getLogger(__name__)

from src.models import Producer, Nomination

from src.schemas import (
    ProducerWinner,
    IntervalWinners,
    Interval
)

class BaseService(ABC):
    def __init__(self, session: Session):
        self.session = session

    @abstractmethod
    def get_or_create(self, obj: BaseModel, commit=True):
        pass

    def commit(self):
        self.session.commit()

    def rollback(self):
        self.session.rollback()

class ProducerService(BaseService):
    def get_or_create(self, producer: Producer, commit=True) -> Producer:
        p = self.get_producer_by_name(producer.name)
        if p:
            return p
        
        self.session.add(producer)
        self.session.flush()
        if commit:
            self.commit()
            self.session.refresh(producer)
        return producer

    def get_producer_by_name(self, name: str) -> Producer:
        stmt = select(Producer).where(Producer.name == name)
        return self.session.scalar(stmt)

class NominationService(BaseService):
    def get_or_create(self, nomination: Nomination, commit=True) -> Nomination:
        n = self.get_nomination_by_title_and_year(nomination.title, nomination.year)
        if n:
            return n

        self.session.add(nomination)
        self.session.flush()
        if commit:
            self.commit()
            self.session.refresh(nomination)

        return nomination

    def update(self, nomination: Nomination) -> Nomination:
        self.commit()
        self.session.refresh(nomination)

        return nomination

    def list_nominations_winner(self) -> list[Nomination]:
        stmt = select(Nomination).options(selectinload(Nomination.producers)).where(Nomination.is_winner == True)
        return self.session.scalars(stmt).all()

    def get_nomination_by_title_and_year(self, title: str, year: int) -> Nomination:
        stmt = select(Nomination).where(
            Nomination.title == title,
            Nomination.year == year
        )
        return self.session.scalar(stmt)

def build_interval_report(winners: list[Nomination]) -> list[IntervalWinners]:
    producers_with_year_winners: dict[str, str, list[int]] = {}
    for nom in winners:
        for p in nom.producers:
            try:
                producers_with_year_winners[p.id]["name"] = p.name
                producers_with_year_winners[p.id]["years"].append(nom.year)
            except KeyError:
                producers_with_year_winners[p.id] = {"name": p.name, "years": [nom.year]}

    interval_winners: dict[str, list[dict]] = {}
    for key, item in producers_with_year_winners.items():
        if len(item["years"]) > 1:
            item["years"] = sorted(item["years"])
            for i in range(1, len(item["years"])):
                previous_year, following_year = (item["years"][i-1], item["years"][i],)
                interval = following_year - previous_year
                data = {
                    "id": key,
                    "name": item["name"],
                    "previous_win": previous_year,
                    "following_win": following_year,
                }
                try:
                    if key in [p["id"] for p in interval_winners[interval]]:
                        for p in interval_winners[interval]:
                            if p["id"] == key:
                                p["previous_win"] = data["previous_win"]
                                p["following_win"] = data["following_win"]
                        continue
                    interval_winners[interval].append(data)
                except KeyError:
                    interval_winners[interval] = [data]
    
    min_key = None
    max_key = None
    try:
        min_key = min([int(k) for k in interval_winners.keys()])
    except ValueError:
        pass

    try:
        max_key = max([int(k) for k in interval_winners.keys()])
    except ValueError:
        pass

    return IntervalWinners(
        min=[Interval(producer=p["name"], interval=min_key, previousWin=p["previous_win"], followingWin=p["following_win"]) for p in interval_winners[min_key]] if min_key is not None else [],
        max=[Interval(producer=p["name"], interval=max_key, previousWin=p["previous_win"], followingWin=p["following_win"]) for p in interval_winners[max_key]] if max_key is not None else []
    )