"""
Modulo de modelos ORM de la base de datos.
Define las clases que mapean las tablas SQLite usando SQLAlchemy.
Representa los productos de maquillaje y el historial del asistente de belleza.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Text, DateTime, Index
from src.infrastructure.db.base_datos import BaseModelo


class ModeloProducto(BaseModelo):
    """
    Modelo ORM que representa la tabla 'productos_maquillaje'.
    """

    __tablename__ = "productos_maquillaje"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    nombre = Column(String(200), nullable=False, index=True)
    marca = Column(String(150), nullable=False)
    categoria = Column(String(80), nullable=False)
    tono = Column(String(50), nullable=False)
    tipo_piel = Column(String(50), nullable=False)
    precio = Column(Float, nullable=False)
    stock = Column(Integer, nullable=False, default=0)
    descripcion = Column(Text, nullable=False)

    __table_args__ = (
        Index("ix_productos_categoria", "categoria"),
        Index("ix_productos_tipo_piel", "tipo_piel"),
        Index("ix_productos_tono", "tono"),
    )

    def __repr__(self) -> str:
        """Retorna una representacion legible del producto para depuracion."""
        return (
            f"<ModeloProducto(id={self.id}, nombre='{self.nombre}', "
            f"categoria='{self.categoria}', precio={self.precio})>"
        )


class ModeloHistorialChat(BaseModelo):
    """
    Modelo ORM que representa la tabla 'historial_chat'.
    """

    __tablename__ = "historial_chat"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    sesion_id = Column(String(100), nullable=False)
    rol = Column(String(20), nullable=False)
    contenido = Column(Text, nullable=False)
    fecha_hora = Column(DateTime, default=datetime.utcnow, nullable=False)

    __table_args__ = (
        Index("ix_historial_chat_sesion_fecha", "sesion_id", "fecha_hora"),
    )

    def __repr__(self) -> str:
        """Retorna una representacion legible del mensaje de chat para depuracion."""
        return (
            f"<ModeloHistorialChat(id={self.id}, sesion='{self.sesion_id}', "
            f"rol='{self.rol}')>"
        )