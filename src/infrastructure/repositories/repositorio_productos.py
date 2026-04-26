"""
Implementacion del repositorio de productos de maquillaje con SQLAlchemy.
"""

from typing import List, Optional
from sqlalchemy.orm import Session

from src.domain.entidades import ProductoMaquillaje
from src.domain.repositorios import IRepositorioProductos
from src.infrastructure.db.modelos import ModeloProducto


class RepositorioSQLProductos(IRepositorioProductos):
    """
    Repositorio concreto de productos de maquillaje usando SQLAlchemy.
    """

    def __init__(self, sesion: Session) -> None:
        """
        Inicializa el repositorio con una sesion activa de base de datos.

        Args:
            sesion: Sesion de SQLAlchemy inyectada por FastAPI.
        """
        self.sesion = sesion

    def obtener_todos(self) -> List[ProductoMaquillaje]:
        """
        Obtiene todos los productos del catalogo de maquillaje.

        Returns:
            Lista con todos los productos registrados en la base de datos.
        """
        modelos = self.sesion.query(ModeloProducto).all()
        return [self._modelo_a_entidad(m) for m in modelos]

    def obtener_por_id(self, producto_id: int) -> Optional[ProductoMaquillaje]:
        """
        Busca un producto por su identificador unico.

        Args:
            producto_id: Identificador unico del producto a buscar.

        Returns:
            El producto encontrado como entidad de dominio, o None si no existe.
        """
        modelo = (
            self.sesion.query(ModeloProducto)
            .filter(ModeloProducto.id == producto_id)
            .first()
        )
        return self._modelo_a_entidad(modelo) if modelo else None

    def obtener_por_categoria(self, categoria: str) -> List[ProductoMaquillaje]:
        """
        Filtra productos por categoria usando busqueda parcial sin distincion de mayusculas.

        Args:
            categoria: Nombre o fragmento de la categoria a buscar (ej: base, labial).

        Returns:
            Lista de productos que coinciden con la categoria indicada.
        """
        modelos = (
            self.sesion.query(ModeloProducto)
            .filter(ModeloProducto.categoria.ilike(f"%{categoria.lower()}%"))
            .all()
        )
        return [self._modelo_a_entidad(m) for m in modelos]

    def obtener_por_tipo_piel(self, tipo_piel: str) -> List[ProductoMaquillaje]:
        """
        Filtra productos por tipo de piel usando busqueda parcial sin distincion de mayusculas.

        Args:
            tipo_piel: Tipo de piel a filtrar (ej: grasa, seca, mixta, todo).

        Returns:
            Lista de productos recomendados para ese tipo de piel.
        """
        modelos = (
            self.sesion.query(ModeloProducto)
            .filter(ModeloProducto.tipo_piel.ilike(f"%{tipo_piel.lower()}%"))
            .all()
        )
        return [self._modelo_a_entidad(m) for m in modelos]

    def obtener_por_tono(self, tono: str) -> List[ProductoMaquillaje]:
        """
        Filtra productos por tono usando busqueda parcial sin distincion de mayusculas.

        Args:
            tono: Tono a filtrar (ej: claro, medio, oscuro, dorado).

        Returns:
            Lista de productos que coinciden con el tono indicado.
        """
        modelos = (
            self.sesion.query(ModeloProducto)
            .filter(ModeloProducto.tono.ilike(f"%{tono.lower()}%"))
            .all()
        )
        return [self._modelo_a_entidad(m) for m in modelos]

    def guardar(self, producto: ProductoMaquillaje) -> ProductoMaquillaje:
        """
        Crea un nuevo producto o actualiza uno existente en la base de datos.

        Si el producto tiene ID y existe en la base de datos, actualiza sus campos.
        Si tiene ID pero no existe, lo crea como nuevo. Si no tiene ID, lo inserta.

        Args:
            producto: Entidad ProductoMaquillaje a persistir.

        Returns:
            La entidad guardada con su ID asignado o actualizado.

        Raises:
            RuntimeError: Si ocurre un error al guardar, revierte la transaccion.
        """
        try:
            if producto.id is not None:
                modelo = (
                    self.sesion.query(ModeloProducto)
                    .filter(ModeloProducto.id == producto.id)
                    .first()
                )

                if not modelo:
                    modelo = self._entidad_a_modelo(producto)
                    self.sesion.add(modelo)
                else:
                    modelo.nombre = producto.nombre
                    modelo.marca = producto.marca
                    modelo.categoria = producto.categoria
                    modelo.tono = producto.tono
                    modelo.tipo_piel = producto.tipo_piel
                    modelo.precio = producto.precio
                    modelo.stock = producto.stock
                    modelo.descripcion = producto.descripcion
            else:
                modelo = self._entidad_a_modelo(producto)
                self.sesion.add(modelo)

            self.sesion.commit()
            self.sesion.refresh(modelo)
            return self._modelo_a_entidad(modelo)

        except Exception as e:
            self.sesion.rollback()
            raise RuntimeError(f"Error guardando producto: {str(e)}") from e

    def eliminar(self, producto_id: int) -> bool:
        """
        Elimina un producto de la base de datos por su ID.

        Args:
            producto_id: Identificador unico del producto a eliminar.

        Returns:
            True si el producto fue eliminado, False si no existia.

        Raises:
            RuntimeError: Si ocurre un error al eliminar, revierte la transaccion.
        """
        try:
            modelo = (
                self.sesion.query(ModeloProducto)
                .filter(ModeloProducto.id == producto_id)
                .first()
            )

            if not modelo:
                return False

            self.sesion.delete(modelo)
            self.sesion.commit()
            return True

        except Exception as e:
            self.sesion.rollback()
            raise RuntimeError(f"Error eliminando producto: {str(e)}") from e

    def _modelo_a_entidad(self, modelo: ModeloProducto) -> ProductoMaquillaje:
        """
        Convierte un modelo ORM en su entidad de dominio correspondiente.

        Args:
            modelo: Instancia de ModeloProducto obtenida de la base de datos.

        Returns:
            Entidad ProductoMaquillaje lista para ser usada en la capa de aplicacion.
        """
        return ProductoMaquillaje(
            id=modelo.id,
            nombre=modelo.nombre,
            marca=modelo.marca,
            categoria=modelo.categoria,
            tono=modelo.tono,
            tipo_piel=modelo.tipo_piel,
            precio=modelo.precio,
            stock=modelo.stock,
            descripcion=modelo.descripcion,
        )

    def _entidad_a_modelo(self, entidad: ProductoMaquillaje) -> ModeloProducto:
        """
        Convierte una entidad de dominio en su modelo ORM correspondiente.

        Args:
            entidad: Entidad ProductoMaquillaje del dominio a persistir.

        Returns:
            Instancia de ModeloProducto lista para ser guardada en la base de datos.
        """
        return ModeloProducto(
            nombre=entidad.nombre,
            marca=entidad.marca,
            categoria=entidad.categoria,
            tono=entidad.tono,
            tipo_piel=entidad.tipo_piel,
            precio=entidad.precio,
            stock=entidad.stock,
            descripcion=entidad.descripcion,
        )