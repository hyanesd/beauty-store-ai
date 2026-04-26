"""
Paquete de la capa de dominio de BeautyStore AI.

Contiene las entidades, interfaces de repositorios y excepciones
que conforman la logica de negocio pura de la tienda de maquillaje.
No depende de ningun framework externo ni de otras capas del sistema.
"""
from .entidades import ProductoMaquillaje, MensajeChat, ContextoChat
from .repositorios import IRepositorioProductos, IRepositorioChat
from .excepciones import (
    ExcepcionDominio,
    ProductoNoEncontrado,
    DatosProductoInvalidos,
    StockInsuficiente,
    ErrorServicioChat,
)

__all__ = [
    "ProductoMaquillaje",
    "MensajeChat",
    "ContextoChat",
    "IRepositorioProductos",
    "IRepositorioChat",
    "ExcepcionDominio",
    "ProductoNoEncontrado",
    "DatosProductoInvalidos",
    "StockInsuficiente",
    "ErrorServicioChat",
]