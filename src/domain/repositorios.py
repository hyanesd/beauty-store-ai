"""
Modulo de interfaces de repositorios del dominio.
Define los contratos abstractos que deben implementar los repositorios
en la capa de infraestructura. Permite que el dominio sea completamente
independiente de la tecnologia de persistencia utilizada.
"""
from abc import ABC, abstractmethod
from typing import List, Optional
from .entidades import ProductoMaquillaje, MensajeChat


class IRepositorioProductos(ABC):
    """
    Contrato para el acceso y gestion de productos de maquillaje.
    Permite abstraer la logica de persistencia sin afectar el dominio.
    """

    @abstractmethod
    def obtener_todos(self) -> List[ProductoMaquillaje]:
        """
        Obtiene todos los productos del catalogo.

        Returns:
            Lista con todos los productos de maquillaje registrados.
        """
        pass

    @abstractmethod
    def obtener_por_id(self, producto_id: int) -> Optional[ProductoMaquillaje]:
        """
        Busca un producto por su ID.

        Args:
            producto_id: Identificador unico del producto.

        Returns:
            El producto encontrado o None si no existe.
        """
        pass

    @abstractmethod
    def obtener_por_categoria(self, categoria: str) -> List[ProductoMaquillaje]:
        """
        Filtra productos por categoria (labial, base, etc).

        Args:
            categoria: Nombre de la categoria a filtrar.

        Returns:
            Lista de productos que pertenecen a la categoria indicada.
        """
        pass

    @abstractmethod
    def obtener_por_tipo_piel(self, tipo_piel: str) -> List[ProductoMaquillaje]:
        """
        Filtra productos segun tipo de piel (grasa, seca, mixta, todo).

        Args:
            tipo_piel: Tipo de piel para el cual aplica el producto.

        Returns:
            Lista de productos recomendados para ese tipo de piel.
        """
        pass

    @abstractmethod
    def obtener_por_tono(self, tono: str) -> List[ProductoMaquillaje]:
        """
        Filtra productos por tono.

        Args:
            tono: Tono de piel o color del producto a filtrar.

        Returns:
            Lista de productos que coinciden con el tono indicado.
        """
        pass

    @abstractmethod
    def guardar(self, producto: ProductoMaquillaje) -> ProductoMaquillaje:
        """
        Guarda o actualiza un producto en el sistema.

        Args:
            producto: Entidad ProductoMaquillaje a persistir.

        Returns:
            El producto guardado con su ID asignado o actualizado.
        """
        pass

    @abstractmethod
    def eliminar(self, producto_id: int) -> bool:
        """
        Elimina un producto por su ID.

        Args:
            producto_id: Identificador unico del producto a eliminar.

        Returns:
            True si el producto fue eliminado correctamente.
        """
        pass


class IRepositorioChat(ABC):
    """
    Contrato para gestionar el historial de conversaciones
    del asistente de belleza con IA.
    """

    @abstractmethod
    def guardar_mensaje(self, mensaje: MensajeChat) -> MensajeChat:
        """
        Guarda un mensaje en la sesion de chat.

        Args:
            mensaje: Entidad MensajeChat a persistir.

        Returns:
            El mensaje guardado con su ID asignado.
        """
        pass

    @abstractmethod
    def obtener_historial_sesion(
        self, sesion_id: str, limite: Optional[int] = None
    ) -> List[MensajeChat]:
        """
        Obtiene el historial completo o limitado de una sesion.

        Args:
            sesion_id: Identificador unico de la sesion de chat.
            limite: Numero maximo de mensajes a retornar. Si es None retorna todos.

        Returns:
            Lista de mensajes de la sesion ordenados cronologicamente.
        """
        pass

    @abstractmethod
    def eliminar_historial_sesion(self, sesion_id: str) -> int:
        """
        Elimina todos los mensajes de una sesion.

        Args:
            sesion_id: Identificador unico de la sesion a limpiar.

        Returns:
            Numero de mensajes eliminados.
        """
        pass

    @abstractmethod
    def obtener_mensajes_recientes(
        self, sesion_id: str, cantidad: int
    ) -> List[MensajeChat]:
        """
        Obtiene los ultimos N mensajes de una sesion.

        Args:
            sesion_id: Identificador unico de la sesion de chat.
            cantidad: Numero de mensajes recientes a recuperar.

        Returns:
            Lista con los ultimos N mensajes de la sesion.
        """
        pass