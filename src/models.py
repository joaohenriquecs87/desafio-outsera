from typing import List
from sqlalchemy import String, Table, ForeignKey, Column, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase):
    pass

nomination_producers = Table(
    "nomiation_producers",
    Base.metadata,
    Column("producer_id", ForeignKey("producers.id")),
    Column("nomination_id", ForeignKey("nominations.id")),
)

class Producer(Base):
    __tablename__ = "producers"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255), unique=True)

    def __repr__(self):
        return f"Producer(id={self.id}, name={self.name})"

class Nomination(Base):
    __tablename__ = "nominations"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(255))
    year: Mapped[int]
    is_winner: Mapped[bool]
    producers: Mapped[List[Producer]] = relationship(secondary=nomination_producers)

    __table_args__ = (
        UniqueConstraint("year", "title", name="uc_nomiantion_year_title"),
    )

    def __repr__(self):
        return f"Nomination(id={self.id}, title={self.title}, year={self.year}, is_winner={self.is_winner})"