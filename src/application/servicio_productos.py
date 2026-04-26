"""
Modulo del servicio de productos de maquillaje.

Implementa los casos de uso del catalogo: listar, buscar, filtrar,
crear, actualizar, eliminar y vender productos de belleza.
"""

from typing import List

from src.domain.entidades import ProductoMaquillaje
from src.domain.repositorios import IRepositorioProductos
from src.domain.excepciones import (
    ProductoNoEncontrado,
    DatosProductoInvalidos,
)
from src.application.dtos import (
    ProductoDTO,
    FiltroProductoDTO,
    ResultadoVentaDTO,
)


class ServicioProductos:
    """
    Servicio de aplicacion para gestionar el catalogo de maquillaje.
    """

    def __init__(self, repositorio: IRepositorioProductos) -> None:
        """
        Inicializa el servicio con el repositorio de productos.

        Args:
            repositorio: Repositorio que implementa IRepositorioProductos.
        """
        self.repositorio = repositorio

    def listar_catalogo(self) -> List[ProductoDTO]:
        """
        Retorna todos los productos del catálogo sin filtros.

        Returns:
            Lista de ProductoDTO con todos los productos disponibles.
        """
        productos = self.repositorio.obtener_todos()
        return [self._entidad_a_dto(p) for p in productos]

    def buscar_por_id(self, producto_id: int) -> ProductoDTO:
        """
        Busca un producto por su identificador único.

        Args:
            producto_id: Identificador del producto a buscar.

        Returns:
            ProductoDTO con los datos del producto encontrado.

        Raises:
            ProductoNoEncontrado: Si no existe un producto con ese ID.
        """
        producto = self.repositorio.obtener_por_id(producto_id)
        if producto is None:
            raise ProductoNoEncontrado(producto_id)
        return self._entidad_a_dto(producto)

    def buscar_con_filtros(self, filtro: FiltroProductoDTO) -> List[ProductoDTO]:
        """
        Filtra el catálogo por categoría, tipo de piel o tono.

        Aplica el primer filtro no nulo encontrado en el DTO. Si no hay
        ningún filtro activo, retorna todos los productos.

        Args:
            filtro: DTO con los criterios de búsqueda opcionales.

        Returns:
            Lista de ProductoDTO que coinciden con el filtro aplicado.
        """
        if filtro.categoria:
            productos = self.repositorio.obtener_por_categoria(filtro.categoria)
        elif filtro.tipo_piel:
            productos = self.repositorio.obtener_por_tipo_piel(filtro.tipo_piel)
        elif filtro.tono:
            productos = self.repositorio.obtener_por_tono(filtro.tono)
        else:
            productos = self.repositorio.obtener_todos()

        return [self._entidad_a_dto(p) for p in productos]

    def listar_disponibles(self) -> List[ProductoDTO]:
        """
        Retorna únicamente los productos que tienen stock disponible.

        Returns:
            Lista de ProductoDTO con stock mayor a cero.
        """
        todos = self.repositorio.obtener_todos()
        disponibles = [p for p in todos if p.tiene_stock()]
        return [self._entidad_a_dto(p) for p in disponibles]

    def registrar_producto(self, dto: ProductoDTO) -> ProductoDTO:
        """
        Crea y persiste un nuevo producto en el catálogo.

        Args:
            dto: DTO con los datos del producto a registrar.

        Returns:
            ProductoDTO con los datos del producto guardado, incluyendo su ID.

        Raises:
            DatosProductoInvalidos: Si los datos del DTO no superan las
                                    validaciones de la entidad de dominio.
        """
        try:
            entidad = self._dto_a_entidad(dto)
        except ValueError as e:
            raise DatosProductoInvalidos(str(e))

        guardado = self.repositorio.guardar(entidad)
        return self._entidad_a_dto(guardado)

    def actualizar_producto(self, producto_id: int, dto: ProductoDTO) -> ProductoDTO:
        """
        Actualiza los datos de un producto existente.

        Args:
            producto_id: Identificador del producto a actualizar.
            dto: DTO con los nuevos datos del producto.

        Returns:
            ProductoDTO con los datos actualizados.

        Raises:
            ProductoNoEncontrado: Si no existe un producto con ese ID.
            DatosProductoInvalidos: Si los nuevos datos no son válidos.
        """
        existente = self.repositorio.obtener_por_id(producto_id)
        if existente is None:
            raise ProductoNoEncontrado(producto_id)

        try:
            entidad = self._dto_a_entidad(dto)
            entidad.id = producto_id
        except ValueError as e:
            raise DatosProductoInvalidos(str(e))

        actualizado = self.repositorio.guardar(entidad)
        return self._entidad_a_dto(actualizado)

    def eliminar_producto(self, producto_id: int) -> bool:
        """
        Elimina un producto del catálogo por su ID.

        Args:
            producto_id: Identificador del producto a eliminar.

        Returns:
            True si el producto fue eliminado correctamente.

        Raises:
            ProductoNoEncontrado: Si no existe un producto con ese ID.
        """
        if self.repositorio.obtener_por_id(producto_id) is None:
            raise ProductoNoEncontrado(producto_id)
        return self.repositorio.eliminar(producto_id)

    def procesar_venta(self, producto_id: int, cantidad: int) -> ResultadoVentaDTO:
        """
        Procesa la compra de un producto reduciendo su stock.

        Args:
            producto_id: Identificador del producto a comprar.
            cantidad: Número de unidades a vender.

        Returns:
            ResultadoVentaDTO con el resumen de la transacción.

        Raises:
            ProductoNoEncontrado: Si no existe un producto con ese ID.
            DatosProductoInvalidos: Si la cantidad es inválida o el stock
                                    es insuficiente.
        """
        producto = self.repositorio.obtener_por_id(producto_id)

        if producto is None:
            raise ProductoNoEncontrado(producto_id)

        try:
            producto.vender(cantidad)
        except ValueError as e:
            raise DatosProductoInvalidos(str(e))

        self.repositorio.guardar(producto)

        return ResultadoVentaDTO(
            producto_id=producto.id,
            nombre=producto.nombre,
            cantidad_vendida=cantidad,
            stock_restante=producto.stock,
            mensaje=(
                f"Compra exitosa. Se vendieron {cantidad} unidad(es) de "
                f"'{producto.nombre}'. Stock restante: {producto.stock}."
            ),
        )

    def _entidad_a_dto(self, producto: ProductoMaquillaje) -> ProductoDTO:
        """
        Convierte una entidad de dominio en su DTO correspondiente.

        Args:
            producto: Entidad ProductoMaquillaje del dominio.

        Returns:
            ProductoDTO listo para ser retornado por la API.
        """
        return ProductoDTO(
            id=producto.id,
            nombre=producto.nombre,
            marca=producto.marca,
            categoria=producto.categoria,
            tipo_piel=producto.tipo_piel,
            tono=producto.tono,
            precio=producto.precio,
            stock=producto.stock,
            descripcion=producto.descripcion,
        )

    def _dto_a_entidad(self, dto: ProductoDTO) -> ProductoMaquillaje:
        """
        Convierte un DTO en una entidad de dominio.

        Args:
            dto: ProductoDTO recibido desde la capa de infraestructura.

        Returns:
            Entidad ProductoMaquillaje lista para ser procesada por el dominio.
        """
        return ProductoMaquillaje(
            id=dto.id,
            nombre=dto.nombre,
            marca=dto.marca,
            categoria=dto.categoria,
            tipo_piel=dto.tipo_piel,
            tono=dto.tono,
            precio=dto.precio,
            stock=dto.stock,
            descripcion=dto.descripcion,
        )