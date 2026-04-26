"""
Modulo de entidades del dominio para la tienda de maquillaje.

Contiene las entidades principales del negocio: ProductoMaquillaje, MensajeChat
y ContextoChat. Estas clases encapsulan la logica de negocio pura,
sin depender de ningun framework externo.
"""

from dataclasses import dataclass
from typing import Optional, List
from datetime import datetime


@dataclass
class ProductoMaquillaje:
    """
    Entidad que representa un producto de maquillaje en el catalogo de la tienda.
    """

    id: Optional[int]
    nombre: str
    marca: str
    categoria: str
    tono: str
    tipo_piel: str
    precio: float
    stock: int
    descripcion: str

    def __post_init__(self) -> None:
        """
        Valida y normaliza los datos del producto al momento de su creacion.

        Raises:
            ValueError: Si el precio es menor o igual a cero, el stock es negativo,
                        o algún campo de texto está vacío.
        """
        # Validaciones numericas
        if self.precio <= 0:
            raise ValueError(
                f"El precio debe ser mayor a 0. Precio recibido: {self.precio}"
            )

        if self.stock < 0:
            raise ValueError(
                f"El stock no puede ser negativo. Stock recibido: {self.stock}"
            )

        # Validaciones de texto
        campos_texto = {
            "nombre": self.nombre,
            "marca": self.marca,
            "categoria": self.categoria,
            "tono": self.tono,
            "tipo_piel": self.tipo_piel,
            "descripcion": self.descripcion,
        }

        for campo, valor in campos_texto.items():
            if not valor or not valor.strip():
                raise ValueError(f"El campo '{campo}' no puede estar vacio.")

        # Normalizacion basica
        self.nombre = self.nombre.strip()
        self.marca = self.marca.strip()
        self.categoria = self.categoria.strip()
        self.tono = self.tono.strip()
        self.tipo_piel = self.tipo_piel.strip()
        self.descripcion = self.descripcion.strip()

    def tiene_stock(self) -> bool:
        """
        Indica si el producto esta disponible para compra.

        Returns:
            True si el stock es mayor a cero, False en caso contrario.
        """
        return self.stock > 0

    def vender(self, cantidad: int) -> None:
        """
        Reduce el inventario al registrar una venta.

        Args:
            cantidad: Número de unidades vendidas. Debe ser al menos 1.

        Raises:
            ValueError: Si la cantidad es menor a 1 o supera el stock disponible.
        """
        if cantidad < 1:
            raise ValueError(
                f"La cantidad vendida debe ser al menos 1. Recibida: {cantidad}"
            )

        if cantidad > self.stock:
            raise ValueError(
                f"Stock insuficiente para '{self.nombre}'. "
                f"Disponible: {self.stock}, solicitado: {cantidad}"
            )

        self.stock -= cantidad

    def reabastecer(self, cantidad: int) -> None:
        """
        Aumenta el inventario del producto.

        Args:
            cantidad: Número de unidades a agregar al stock. Debe ser al menos 1.

        Raises:
            ValueError: Si la cantidad es menor a 1.
        """
        if cantidad < 1:
            raise ValueError(
                f"La cantidad a reabastecer debe ser al menos 1. Recibida: {cantidad}"
            )

        self.stock += cantidad


@dataclass
class MensajeChat:
    """
    Entidad que representa un mensaje dentro de una sesion de chat.
    """

    id: Optional[int]
    sesion_id: str
    rol: str
    contenido: str
    fecha_hora: datetime

    def __post_init__(self) -> None:
        """
        Valida y normaliza los datos del mensaje al momento de su creacion.

        Raises:
            ValueError: Si el rol no es válido, el contenido está vacío
                        o el sesion_id está vacío.
        """
        roles_validos = {"usuario", "asistente"}

        if self.rol not in roles_validos:
            raise ValueError(
                f"El rol debe ser 'usuario' o 'asistente'. Rol recibido: '{self.rol}'"
            )

        if not self.contenido or not self.contenido.strip():
            raise ValueError("El contenido del mensaje no puede estar vacio.")

        if not self.sesion_id or not self.sesion_id.strip():
            raise ValueError("El sesion_id no puede estar vacio.")

        # Normalizacion
        self.contenido = self.contenido.strip()
        self.sesion_id = self.sesion_id.strip()

    def es_del_usuario(self) -> bool:
        """
        Indica si el mensaje fue enviado por el usuario.

        Returns:
            True si el rol es 'usuario', False en caso contrario.
        """
        return self.rol == "usuario"

    def es_del_asistente(self) -> bool:
        """
        Indica si el mensaje fue enviado por el asistente de belleza.

        Returns:
            True si el rol es 'asistente', False en caso contrario.
        """
        return self.rol == "asistente"


@dataclass
class ContextoChat:
    """
    Value Object que encapsula el historial reciente de una conversacion.
    """

    mensajes: List[MensajeChat]
    max_mensajes: int = 6

    def obtener_recientes(self) -> List[MensajeChat]:
        """
        Retorna los mensajes más recientes según el límite configurado.

        Returns:
            Lista con los últimos max_mensajes mensajes del historial.
        """
        return self.mensajes[-self.max_mensajes:]

    def formatear_para_prompt(self) -> str:
        """
        Genera un texto con el historial listo para IA.

        Returns:
            Cadena de texto con los mensajes recientes formateados
            como 'Cliente: ...' o 'Asistente: ...' separados por saltos de línea.
        """
        lineas = []

        for msg in self.obtener_recientes():
            prefijo = "Cliente" if msg.es_del_usuario() else "Asistente"
            lineas.append(f"{prefijo}: {msg.contenido}")

        return "\n".join(lineas)