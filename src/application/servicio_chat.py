"""
Modulo del servicio de chat con IA para asistente de belleza.
Procesa mensajes de clientes y recomienda productos de maquillaje
segun tipo de piel, tono y preferencias usando IA.
"""
from datetime import datetime
from typing import List, Optional
from src.domain.entidades import MensajeChat, ContextoChat
from src.domain.repositorios import IRepositorioProductos, IRepositorioChat
from src.domain.excepciones import ErrorServicioChat
from src.application.dtos import (
    SolicitudChatDTO,
    RespuestaChatDTO,
    HistorialMensajeDTO,
)


class ServicioChat:
    """
    Servicio de asistente virtual de belleza con IA.
    """

    def __init__(
        self,
        repositorio_productos: IRepositorioProductos,
        repositorio_chat: IRepositorioChat,
        servicio_ia,
    ) -> None:
        """
        Inicializa el servicio de chat con sus dependencias.

        Args:
            repositorio_productos: Repositorio para acceder al catálogo de productos.
            repositorio_chat: Repositorio para persistir el historial de mensajes.
            servicio_ia: Servicio de inteligencia artificial para generar respuestas.
        """
        self.repositorio_productos = repositorio_productos
        self.repositorio_chat = repositorio_chat
        self.servicio_ia = servicio_ia

    async def procesar_mensaje(
        self, solicitud: SolicitudChatDTO
    ) -> RespuestaChatDTO:
        """
        Procesa el mensaje de un cliente y retorna la respuesta del asistente de belleza.

        Obtiene el catálogo de productos, construye el contexto conversacional,
        consulta la IA y persiste los mensajes de la sesión.

        Args:
            solicitud: DTO con el mensaje del usuario y el identificador de sesión.

        Returns:
            RespuestaChatDTO con la respuesta generada por la IA.

        Raises:
            ErrorServicioChat: Si no hay productos disponibles, la IA no responde
                               o ocurre cualquier error durante el procesamiento.
        """
        try:
            # 1. Obtener productos
            catalogo = self.repositorio_productos.obtener_todos()
            if not catalogo:
                raise ErrorServicioChat("No hay productos disponibles.")

            # 2. Contexto
            mensajes = self.repositorio_chat.obtener_mensajes_recientes(
                solicitud.sesion_id, 6
            )
            contexto = ContextoChat(mensajes=mensajes, max_mensajes=6)

            # 3. Llamar IA 
            respuesta_ia = await self.servicio_ia.generar_respuesta(
                mensaje_usuario=solicitud.mensaje,
                catalogo=catalogo,
                contexto=contexto,
            )

            # Validacion mejorada: evita respuestas vacias o solo espacios
            if not respuesta_ia or not respuesta_ia.strip():
                raise ErrorServicioChat(
                    "La IA no generó una respuesta válida."
                )

            ahora = datetime.utcnow()

            # 4. Guardar mensajes
            self.repositorio_chat.guardar_mensaje(
                MensajeChat(
                    id=None,
                    sesion_id=solicitud.sesion_id,
                    rol="usuario",
                    contenido=solicitud.mensaje,
                    fecha_hora=ahora,
                )
            )
            self.repositorio_chat.guardar_mensaje(
                MensajeChat(
                    id=None,
                    sesion_id=solicitud.sesion_id,
                    rol="asistente",
                    contenido=respuesta_ia,
                    fecha_hora=ahora,
                )
            )

            return RespuestaChatDTO(
                sesion_id=solicitud.sesion_id,
                mensaje_usuario=solicitud.mensaje,
                respuesta_asistente=respuesta_ia,
                fecha_hora=ahora,
            )

        except Exception as e:
            # Logging claro para depuracion
            print("ERROR EN ServicioChat:", str(e))
            raise ErrorServicioChat(
                f"Error procesando mensaje de chat: {str(e)}"
            )

    def obtener_historial(
        self, sesion_id: str, limite: Optional[int] = 10
    ) -> List[HistorialMensajeDTO]:
        """
        Retorna el historial de mensajes de una sesión de chat.

        Args:
            sesion_id: Identificador único de la sesión.
            limite: Número máximo de mensajes a retornar. Por defecto 10.

        Returns:
            Lista de HistorialMensajeDTO con los mensajes de la sesión.
        """
        mensajes = self.repositorio_chat.obtener_historial_sesion(
            sesion_id, limite
        )
        return [
            HistorialMensajeDTO(
                id=m.id,
                rol=m.rol,
                contenido=m.contenido,
                fecha_hora=m.fecha_hora,
            )
            for m in mensajes
        ]

    def limpiar_sesion(self, sesion_id: str) -> int:
        """
        Elimina todos los mensajes de una sesión de chat.

        Args:
            sesion_id: Identificador único de la sesión a limpiar.

        Returns:
            Número de mensajes eliminados.
        """
        return self.repositorio_chat.eliminar_historial_sesion(sesion_id)