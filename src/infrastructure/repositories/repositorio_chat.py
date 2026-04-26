"""
Implementacion del repositorio de chat con SQLAlchemy.
Implementa IRepositorioChat para persistir el historial de
conversaciones en la tabla 'historial_chat' de SQLite.
"""
from datetime import datetime
from typing import List, Optional
from sqlalchemy.orm import Session
from src.domain.entidades import MensajeChat
from src.domain.repositorios import IRepositorioChat
from src.infrastructure.db.modelos import ModeloHistorialChat


class RepositorioSQLChat(IRepositorioChat):
    """
    Repositorio concreto del historial de chat usando SQLAlchemy.
    """

    def __init__(self, sesion: Session) -> None:
        """
        Inicializa el repositorio con una sesion activa de base de datos.

        Args:
            sesion: Sesion de SQLAlchemy inyectada por FastAPI.
        """
        self.sesion = sesion

    def guardar_mensaje(self, mensaje: MensajeChat) -> MensajeChat:
        """
        Persiste un mensaje de chat en la base de datos.

        Args:
            mensaje: Entidad MensajeChat a guardar.

        Returns:
            La entidad MensajeChat guardada con su ID asignado.

        Raises:
            RuntimeError: Si ocurre un error al guardar, revierte la transaccion.
        """
        try:
            modelo = self._entidad_a_modelo(mensaje)
            self.sesion.add(modelo)
            self.sesion.commit()
            self.sesion.refresh(modelo)
            return self._modelo_a_entidad(modelo)
        except Exception as e:
            self.sesion.rollback()
            raise RuntimeError(f"Error guardando mensaje: {str(e)}") from e

    def obtener_historial_sesion(
        self, sesion_id: str, limite: Optional[int] = None
    ) -> List[MensajeChat]:
        """
        Obtiene el historial completo o limitado de una sesion de chat.

        Args:
            sesion_id: Identificador unico de la sesion de chat.
            limite: Numero maximo de mensajes a retornar. Si es None retorna todos.

        Returns:
            Lista de MensajeChat ordenados cronologicamente de forma ascendente.

        Raises:
            RuntimeError: Si ocurre un error al consultar la base de datos.
        """
        try:
            if limite is not None:
                modelos = (
                    self.sesion.query(ModeloHistorialChat)
                    .filter(ModeloHistorialChat.sesion_id == sesion_id)
                    .order_by(ModeloHistorialChat.fecha_hora.desc())
                    .limit(limite)
                    .all()
                )
                modelos.reverse()
            else:
                modelos = (
                    self.sesion.query(ModeloHistorialChat)
                    .filter(ModeloHistorialChat.sesion_id == sesion_id)
                    .order_by(ModeloHistorialChat.fecha_hora.asc())
                    .all()
                )
            return [self._modelo_a_entidad(m) for m in modelos]
        except Exception as e:
            raise RuntimeError(f"Error obteniendo historial: {str(e)}") from e

    def eliminar_historial_sesion(self, sesion_id: str) -> int:
        """
        Elimina todos los mensajes de una sesion de chat.

        Args:
            sesion_id: Identificador unico de la sesion a limpiar.

        Returns:
            Numero de mensajes eliminados.

        Raises:
            RuntimeError: Si ocurre un error al eliminar, revierte la transaccion.
        """
        try:
            cantidad = (
                self.sesion.query(ModeloHistorialChat)
                .filter(ModeloHistorialChat.sesion_id == sesion_id)
                .delete()
            )
            self.sesion.commit()
            return cantidad
        except Exception as e:
            self.sesion.rollback()
            raise RuntimeError(f"Error eliminando historial: {str(e)}") from e

    def obtener_mensajes_recientes(
        self, sesion_id: str, cantidad: int
    ) -> List[MensajeChat]:
        """
        Obtiene los ultimos N mensajes de una sesion de chat.

        Args:
            sesion_id: Identificador unico de la sesion de chat.
            cantidad: Numero de mensajes recientes a recuperar.

        Returns:
            Lista de MensajeChat ordenados cronologicamente de forma ascendente.

        Raises:
            RuntimeError: Si ocurre un error al consultar la base de datos.
        """
        try:
            modelos = (
                self.sesion.query(ModeloHistorialChat)
                .filter(ModeloHistorialChat.sesion_id == sesion_id)
                .order_by(ModeloHistorialChat.fecha_hora.desc())
                .limit(cantidad)
                .all()
            )
            modelos.reverse()
            return [self._modelo_a_entidad(m) for m in modelos]
        except Exception as e:
            raise RuntimeError(f"Error obteniendo mensajes recientes: {str(e)}") from e

    def _modelo_a_entidad(self, modelo: ModeloHistorialChat) -> MensajeChat:
        """
        Convierte un modelo ORM de chat en su entidad de dominio.

        Args:
            modelo: Instancia de ModeloHistorialChat obtenida de la base de datos.

        Returns:
            Entidad MensajeChat lista para ser usada en la capa de aplicacion.
        """
        return MensajeChat(
            id=modelo.id,
            sesion_id=modelo.sesion_id,
            rol=modelo.rol,
            contenido=modelo.contenido,
            fecha_hora=modelo.fecha_hora or datetime.utcnow(),
        )

    def _entidad_a_modelo(self, entidad: MensajeChat) -> ModeloHistorialChat:
        """
        Convierte una entidad de dominio en su modelo ORM de chat.

        Args:
            entidad: Entidad MensajeChat del dominio a persistir.

        Returns:
            Instancia de ModeloHistorialChat lista para ser guardada en la base de datos.
        """
        return ModeloHistorialChat(
            sesion_id=entidad.sesion_id,
            rol=entidad.rol,
            contenido=entidad.contenido,
            fecha_hora=entidad.fecha_hora or datetime.utcnow(),
        )