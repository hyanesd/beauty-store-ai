"""
Paquete de la capa de aplicacion de BeautyStore AI.

Contiene los servicios de casos de uso y los DTOs para transferencia
de datos. Depende del dominio pero no de la infraestructura.
"""

from .servicio_productos import ServicioProductos
from .servicio_chat import ServicioChat
from .dtos import (
    ProductoDTO,
    FiltroProductoDTO,
    VentaDTO,
    ResultadoVentaDTO,
    SolicitudChatDTO,
    RespuestaChatDTO,
    HistorialMensajeDTO,
)

__all__ = [
    "ServicioProductos",
    "ServicioChat",
    "ProductoDTO",
    "FiltroProductoDTO",
    "VentaDTO",
    "ResultadoVentaDTO",
    "SolicitudChatDTO",
    "RespuestaChatDTO",
    "HistorialMensajeDTO",
]