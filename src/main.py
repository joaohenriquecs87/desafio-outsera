import logging
from logging import Logger
from contextlib import asynccontextmanager
from typing import Annotated
from sqlite3 import Connection

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s",
)

from fastapi import FastAPI, Depends, Request
from src import config
from src.database import create_db_and_tables, get_connection
from src.importer import import_csv
from src.services import ProducerService, build_interval_report

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Iniciando aplicação")
    conn = get_connection()
    create_db_and_tables(conn)
    import_csv(conn, config.CSV_PATH)
    app.state.db = conn
    yield
    conn.close()
    logger.info("Aplicação encerrada.")

def get_db(request: Request) -> Connection:
    return request.app.state.db

DbSession = Annotated[Connection, Depends(get_db)]

app = FastAPI(
    lifespan=lifespan,
    telemetry={"tracing": False, "metrics": False, "logs": False},
)

@app.get("/interval-winners")
def interval_winners(conn: DbSession):
    producers_winners = ProducerService(conn).list_producers_with_winner_and_year()
    return build_interval_report(producers_winners)