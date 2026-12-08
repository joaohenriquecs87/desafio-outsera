import logging
from abc import ABC, abstractmethod
from sqlite3 import Connection
from pydantic import BaseModel

logger = logging.getLogger(__name__)

from src.schemas import (
    Producer,
    ProducerWinner,
    Nomination,
    NominationProducer,
    IntervalWinners,
    Interval
)

class BaseService(ABC):
    def __init__(self, conn: Connection):
        self.connection = conn

    @abstractmethod
    def create(self, obj: BaseModel, commit=True):
        pass

    def commit(self):
        self.connection.commit()

    def rollback(self):
        self.connection.rollback()

class ProducerService(BaseService):
    def create(self, producer: Producer, commit=True):
        cursor = self.connection.cursor()

        cursor.execute(
            "INSERT INTO producers (name) VALUES (?)",
            (producer.name.strip(),),
        )

        producer.id = cursor.lastrowid

        if commit:
            self.commit()

    def get_producer_by_name(self, name: str) -> Producer:
        cursor = self.connection.cursor()
        cursor.execute(
            "SELECT id, name FROM producers WHERE name = ?",
            (name,),
        )
        row = cursor.fetchone()
        return Producer(id=row[0], name=row[1])

    def list_producers_with_winner_and_year(self) -> list[ProducerWinner]:
        cursor = self.connection.cursor()
        cursor.execute(
            """
                SELECT 
                    p.id,
                    p.name,
                    n.year,
                    n.is_winner 
                FROM producers p 
                JOIN nomination_producers np on np.producer_id = p.id
                JOIN nominations n on n.id = np.nomination_id
                WHERE n.is_winner = 1
                ORDER BY p.name;
            """
        )

        rows = cursor.fetchall()
        return [ProducerWinner(id=r[0], name=r[1], year=r[2], is_winner=r[3]) for r in rows]


class NominationService(BaseService):
    def create(self, nomination: Nomination, commit=True):
        cursor = self.connection.cursor()

        cursor.execute(
            "INSERT INTO nominations (title, studios, year, is_winner) VALUES (?, ?, ?, ?)",
            (
                nomination.title.strip(),
                nomination.studios.strip(),
                nomination.year,
                nomination.is_winner,
            ),
        )

        nomination.id = cursor.lastrowid

        if commit:
            self.commit()

    def get_nomination_by_title_and_year(self, title: str, year: int) -> Nomination:
            cursor = self.connection.cursor()
            cursor.execute(
                "SELECT id, title, studios, year, is_winner FROM nominations WHERE title = ? AND year = ?",
                (title, year,),
            )
            row = cursor.fetchone()
            return Nomination(
                id=row[0],
                title=row[1],
                studios=row[2],
                year=row[3],
                is_winner=row[4],
            )

class NominationProducerService(BaseService):
    def create(self, nomination_producer: NominationProducer, commit=True):
        cursor = self.connection.cursor()

        cursor.execute(
            "INSERT INTO nomination_producers (nomination_id, producer_id) VALUES (?, ?)",
            (
                nomination_producer.nomination_id,
                nomination_producer.producer_id,
            ),
        )

        if commit:
            self.commit()

def build_interval_report(winners: list[ProducerWinner]) -> list[IntervalWinners]:
    producers_with_year_winners: dict[str, str, list[int]] = {}
    for pw in winners:
        try:
            producers_with_year_winners[pw.id]["name"] = pw.name
            producers_with_year_winners[pw.id]["years"].append(pw.year)
        except KeyError:
            producers_with_year_winners[pw.id] = {"name": pw.name, "years": [pw.year]}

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