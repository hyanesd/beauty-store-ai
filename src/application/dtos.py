"""
Modulo de DTOs (Data Transfer Objects) de la capa de aplicacion.
DTOs adaptados para una tienda de maquillaje con asistente de belleza.
"""
from typing import Optional
from datetime import datetime
from pydantic import BaseModel, field_validator, ConfigDict


class ProductoDTO(BaseModel):
    """
    DTO para productos de maquillaje.
    """

    model_config = ConfigDict(from_attributes=True)

    id: Optional[int] = None
    nombre: str
    marca: str
    categoria: str
    tipo_piel: str
    tono: str
    precio: float
    stock: int
    descripcion: str

    @field_validator("nombre", "marca", "categoria", "tipo_piel", "tono", "descripcion")
    @classmethod
    def validar_strings_no_vacios(cls, valor: str) -> str:
        """Valida que los campos de texto no estén vacíos ni contengan solo espacios."""
        if not valor or not valor.strip():
            raise ValueError("Los campos de texto no pueden estar vacíos.")
        return valor.strip()

    @field_validator("precio")
    @classmethod
    def validar_precio_positivo(cls, valor: float) -> float:
        """Valida que el precio sea un valor mayor a cero."""
        if valor <= 0:
            raise ValueError("El precio debe ser mayor a 0.")
        return valor

    @field_validator("stock")
    @classmethod
    def validar_stock_no_negativo(cls, valor: int) -> int:
        """Valida que el stock no sea un valor negativo."""
        if valor < 0:
            raise ValueError("El stock no puede ser negativo.")
        return valor


class FiltroProductoDTO(BaseModel):
    """
    DTO para filtrar productos de maquillaje.
    """

    categoria: Optional[str] = None
    tipo_piel: Optional[str] = None
    tono: Optional[str] = None

    @field_validator("categoria", "tipo_piel", "tono")
    @classmethod
    def limpiar_filtros(cls, valor: Optional[str]) -> Optional[str]:
        """Limpia los filtros eliminando espacios y convierte cadenas vacías a None"""
        if valor is None:
            return valor
        valor = valor.strip()
        return valor if valor else None


class VentaDTO(BaseModel):
    """
    DTO para registrar la compra de un producto.
    """

    cantidad: int = 1

    @field_validator("cantidad")
    @classmethod
    def validar_cantidad_positiva(cls, valor: int) -> int:
        """Valida que la cantidad a comprar sea al menos uno."""
        if valor < 1:
            raise ValueError("La cantidad debe ser al menos 1.")
        return valor


class ResultadoVentaDTO(BaseModel):
    """
    DTO con el resultado de una compra.
    """

    producto_id: int
    nombre: str
    cantidad_vendida: int
    stock_restante: int
    mensaje: str


class SolicitudChatDTO(BaseModel):
    """
    DTO para mensajes del asistente de belleza.
    """

    sesion_id: Optional[str] = None
    mensaje: str

    @field_validator("mensaje")
    @classmethod
    def validar_mensaje_no_vacio(cls, valor: str) -> str:
        """Valida que el mensaje del usuario no esté vacío."""
        if not valor or not valor.strip():
            raise ValueError("El mensaje no puede estar vacío.")
        return valor.strip()

    @field_validator("sesion_id")
    @classmethod
    def validar_sesion_no_vacia(cls, valor: Optional[str]) -> Optional[str]:
        """Valida que el sesion_id, si se proporciona, no sea una cadena vacía."""
        if valor is None:
            return valor
        if not valor.strip():
            raise ValueError("El sesion_id no puede estar vacío.")
        return valor.strip()


class RespuestaChatDTO(BaseModel):
    """
    DTO con la respuesta del asistente de belleza.
    """

    sesion_id: str
    mensaje_usuario: str
    respuesta_asistente: str
    fecha_hora: datetime


class HistorialMensajeDTO(BaseModel):
    """
    DTO para historial de chat.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    rol: str
    contenido: str
    fecha_hora: datetime