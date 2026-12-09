import csv
import logging
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)

from src.services import ProducerService, NominationService
from src.models import Producer, Nomination

def _parse_csv(path: str) -> list[dict[str, str]]:
    csv_list: list[dict[str, str]] = []
    with open(path, "r") as csvfile:
        filereader = csv.DictReader(csvfile, delimiter=";")
        for row in filereader:
            csv_list.append(row)
    return csv_list

def import_csv(session: Session, path: str):
    producer_service = ProducerService(session)
    nomination_service = NominationService(session)

    list_parsed = _parse_csv(path)

    for line in list_parsed:
        producers_list: list[Producer] = []
        for producer_name in line["producers"].split(","):
            if " and " in producer_name:
                for p_name in producer_name.split(" and "):
                    if len(p_name) < 1:
                        continue
                    producer = Producer(name=p_name.strip())
                    try:
                        producer = producer_service.get_or_create(producer, commit=False)
                        producers_list.append(producer)
                    except Exception as e:
                        logger.exception("Erro desconhecido: %s", e, exc_info=True)
            else:
                producer = Producer(name=producer_name.strip())
                try:
                    producer = producer_service.get_or_create(producer, commit=False)
                    producers_list.append(producer)
                except Exception as e:
                    logger.error("Erro desconhecido: %s", e, exc_info=True)

        nomination = Nomination()
        nomination.is_winner = line["winner"].lower().strip() == "yes"
        nomination.title = line["title"].strip()
        nomination.studios = line["studios"].strip()
        nomination.year = int(line["year"])
        nomination.producers = producers_list

        try:
            nomination = nomination_service.get_or_create(nomination, commit=False)
        except Exception as e:
            logger.error("Falha ao criar nomination com titulo '%s' e ano '%s': %s", nomination.title, nomination.year, e, exc_info=True)
            return

    try:
        producer_service.commit()
        nomination_service.commit()
    except Exception as e:
        logger.error("Falha ao commitar transações. Fazendo rollback: %s", e, exc_info=True)
        producer_service.rollback()
        nomination_service.rollback()