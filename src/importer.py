import csv
import logging
from sqlite3 import IntegrityError, Connection

logger = logging.getLogger(__name__)

from src.services import ProducerService, NominationService, NominationProducerService
from src.schemas import Producer, Nomination, NominationProducer

def _parse_csv(path: str) -> list[dict[str, str]]:
    csv_list: list[dict[str, str]] = []
    with open(path, "r") as csvfile:
        filereader = csv.DictReader(csvfile, delimiter=";")
        for row in filereader:
            csv_list.append(row)
    return csv_list

def import_csv(conn: Connection, path: str):
    producer_service = ProducerService(conn)
    nomination_service = NominationService(conn)
    nomination_producer_service = NominationProducerService(conn)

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
                        producer_service.create(producer, commit=False)
                    except IntegrityError:
                        logger.info("'%s' já existe no banco. Buscando o atual.", p_name.strip())
                        producer = producer_service.get_producer_by_name(p_name.strip())
                    except Exception as e:
                        logger.exception("Erro desconhecido: %s", e, exc_info=True)
                    finally:
                        producers_list.append(producer)
            else:
                producer = Producer(name=producer_name.strip())
                try:
                    producer_service.create(producer, commit=False)
                except IntegrityError:
                    logger.info("'%s' já existe no banco. Buscando o atual.", producer_name.strip())
                    producer = producer_service.get_producer_by_name(producer_name.strip())
                except Exception as e:
                    logger.error("Erro desconhecido: %s", e, exc_info=True)
                finally:
                    producers_list.append(producer)

        nomination = Nomination(
            is_winner=line["winner"].lower().strip() == "yes",
            title=line["title"].strip(),
            studios=line["studios"].strip(),
            year=int(line["year"])
        )

        try:
            nomination_service.create(nomination)
        except IntegrityError:
            logger.info(
                "Titulo '%s' com ano '%s' já existem no banco. Buscando o atual.",
                nomination.title,
                nomination.year
            )
            nomination = nomination_service.get_nomination_by_title_and_year(nomination.title, nomination.year)
        except Exception as e:
            logger.error("Falha ao criar nomination com titulo '%s' e ano '%s': %s", nomination.title, nomination.year, e, exc_info=True)
            return

        for producer in producers_list:
            nomination_producer = NominationProducer(nomination_id=nomination.id, producer_id=producer.id)
            try:
                nomination_producer_service.create(nomination_producer, commit=False)
            except Exception as e:
                logger.error("Falha ao criar relacionamento entre '%s' e '%s': %s", nomination.title, producer.name, e, exc_info=True)

    try:
        producer_service.commit()
        nomination_service.commit()
        nomination_producer_service.commit()
    except Exception as e:
        logger.error("Falha ao commitar transações. Fazendo rollback: %s", e, exc_info=True)
        producer_service.rollback()
        nomination_service.rollback()
        nomination_producer_service.rollback()