"""
Modulo de excepciones del dominio de la tienda de maquillaje.
Define errores especificos del negocio para un manejo de excepciones
mas preciso y descriptivo que las excepciones genericas de Python.
"""


class ExcepcionDominio(Exception):
    """
    Clase base para todas las excepciones del dominio.
    """

    def __init__(self, mensaje: str) -> None:
        """
        Inicializa la excepcion con un mensaje descriptivo.

        Args:
            mensaje: Descripcion del error ocurrido.
        """
        self.mensaje = mensaje
        super().__init__(self.mensaje)


class ProductoNoEncontrado(ExcepcionDominio):
    """
    Se lanza cuando no existe un producto con el ID solicitado.
    """

    def __init__(self, producto_id: int) -> None:
        """
        Inicializa la excepcion con el ID del producto no encontrado.

        Args:
            producto_id: Identificador del producto que no existe en el catalogo.
        """
        super().__init__(
            f"Producto con ID {producto_id} no encontrado en el catalogo."
        )
        self.producto_id = producto_id


class DatosProductoInvalidos(ExcepcionDominio):
    """
    Se lanza cuando los datos de un producto no cumplen las reglas de negocio.
    """

    def __init__(self, mensaje: str) -> None:
        """
        Inicializa la excepcion con el detalle del dato invalido.

        Args:
            mensaje: Descripcion del dato que no cumple las reglas de negocio.
        """
        super().__init__(f"Datos de producto invalidos: {mensaje}")


class StockInsuficiente(ExcepcionDominio):
    """
    Se lanza al intentar vender mas unidades de las disponibles en inventario.
    """

    def __init__(self, nombre: str, disponible: int, solicitado: int) -> None:
        """
        Inicializa la excepcion con la informacion del stock disponible y solicitado.

        Args:
            nombre: Nombre del producto con stock insuficiente.
            disponible: Cantidad de unidades disponibles en inventario.
            solicitado: Cantidad de unidades que se intentaron vender.
        """
        super().__init__(
            f"Stock insuficiente para '{nombre}'. "
            f"Disponible: {disponible}, solicitado: {solicitado}."
        )
        self.disponible = disponible
        self.solicitado = solicitado


class ErrorServicioChat(ExcepcionDominio):
    """
    Se lanza cuando ocurre un fallo en el asistente de belleza con IA.
    """

    def __init__(self, mensaje: str) -> None:
        """
        Inicializa la excepcion con el detalle del fallo ocurrido en el asistente.

        Args:
            mensaje: Descripcion del error generado por el servicio de IA.
        """
        super().__init__(f"Error en el asistente de belleza: {mensaje}")