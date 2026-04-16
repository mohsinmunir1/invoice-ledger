from collections.abc import Generator

from fastapi import Depends

from .config import Settings, get_settings
from .database import get_connection
from .repositories.invoice_repository import InvoiceRepository
from .services.invoice_service import InvoiceService


def get_db(settings: Settings = Depends(get_settings)) -> Generator:
    yield from get_connection(settings)


def get_invoice_repository(conn=Depends(get_db)) -> InvoiceRepository:
    return InvoiceRepository(conn)


def get_invoice_service(repo=Depends(get_invoice_repository)) -> InvoiceService:
    return InvoiceService(repo)
