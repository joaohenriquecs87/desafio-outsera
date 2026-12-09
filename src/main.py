import logging
from logging import Logger
from contextlib import asynccontextmanager
from typing import Annotated
from sqlalchemy.orm import Session

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s",
)

from fastapi import FastAPI, Depends, Request
from src import config
from src.database import get_session
from src.importer import import_csv
from src.services import NominationService, build_interval_report

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Iniciando aplicação")
    session = get_session()
    import_csv(session, config.CSV_PATH)
    app.state.session = session
    yield
    session.close()
    logger.info("Aplicação encerrada.")

def get_db(request: Request) -> Session:
    return request.app.state.session

DbSession = Annotated[Session, Depends(get_db)]

app = FastAPI(
    lifespan=lifespan,
    telemetry={"tracing": False, "metrics": False, "logs": False},
)

@app.get("/interval-winners")
def interval_winners(session: DbSession):
    nominations_winners = NominationService(session).list_nominations_winner()
    return build_interval_report(nominations_winners)