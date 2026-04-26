"""
Modulo de configuracion de la base de datos con SQLAlchemy.

Configura la conexion, la sesion de base de datos y
provee funciones para inicializar el esquema y datos iniciales
de la tienda de maquillaje.
"""

import os
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session, declarative_base

URL_BASE_DATOS = os.getenv("DATABASE_URL", "sqlite:///./data/beauty_store.db")

motor = create_engine(
    URL_BASE_DATOS,
    connect_args={"check_same_thread": False},
    echo=False,
)

FabricaSesion = sessionmaker(autocommit=False, autoflush=False, bind=motor)

BaseModelo = declarative_base()


def obtener_sesion() -> Generator[Session, None, None]:
    """
    Dependencia de FastAPI para inyectar sesiones de base de datos.

    Garantiza que la sesion se cierre correctamente al finalizar cada request.
    """
    sesion = FabricaSesion()
    try:
        yield sesion
    finally:
        sesion.close()


def inicializar_bd() -> None:
    """
    Crea las tablas de la base de datos y carga datos iniciales
    de productos de maquillaje si la base esta vacia.
    """
    from src.infrastructure.db import modelos  # noqa: F401

    BaseModelo.metadata.create_all(bind=motor)

    from src.infrastructure.db.datos_iniciales import cargar_productos_ejemplo

    sesion = FabricaSesion()
    try:
        cargar_productos_ejemplo(sesion)
    finally:
        sesion.close()