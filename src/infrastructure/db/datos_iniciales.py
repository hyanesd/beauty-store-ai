"""
Modulo para cargar el catalogo inicial de productos de maquillaje.
Inserta productos de ejemplo al iniciar la aplicacion si la
base de datos esta vacia.
"""
from sqlalchemy.orm import Session
from src.infrastructure.db.modelos import ModeloProducto


def cargar_productos_ejemplo(sesion: Session) -> None:
    """
    Carga el catalogo inicial de productos de maquillaje si la base de datos esta vacia.

    Si ya existen productos registrados, la funcion no realiza ninguna accion
    para evitar duplicados en cada reinicio de la aplicacion.

    Args:
        sesion: Sesion activa de SQLAlchemy para interactuar con la base de datos.

    Raises:
        RuntimeError: Si ocurre un error al insertar los productos iniciales,
                      revierte la transaccion y propaga el error.
    """
    try:
        if sesion.query(ModeloProducto).count() > 0:
            return

        catalogo_inicial = [
            ModeloProducto(
                nombre="Base Fit Me",
                marca="Maybelline",
                categoria="Base",
                tono="Claro",
                tipo_piel="Grasa",
                precio=12.99,
                stock=20,
                descripcion="Base liquida con acabado mate ideal para piel grasa.",
            ),
            ModeloProducto(
                nombre="Labial Matte Ink",
                marca="Maybelline",
                categoria="Labial",
                tono="Rojo",
                tipo_piel="Todo",
                precio=9.99,
                stock=30,
                descripcion="Labial liquido de larga duracion con acabado mate intenso.",
            ),
            ModeloProducto(
                nombre="Corrector Instant Age Rewind",
                marca="Maybelline",
                categoria="Corrector",
                tono="Medio",
                tipo_piel="Seca",
                precio=10.50,
                stock=15,
                descripcion="Corrector con tratamiento anti-edad que ilumina la piel.",
            ),
            ModeloProducto(
                nombre="Polvo Compacto Fit Me",
                marca="Maybelline",
                categoria="Polvo",
                tono="Claro",
                tipo_piel="Mixta",
                precio=11.00,
                stock=25,
                descripcion="Polvo compacto que controla el brillo y fija el maquillaje.",
            ),
            ModeloProducto(
                nombre="Paleta de Sombras Nude",
                marca="Huda Beauty",
                categoria="Sombras",
                tono="Neutro",
                tipo_piel="Todo",
                precio=35.00,
                stock=10,
                descripcion="Paleta de sombras con tonos neutros para looks naturales.",
            ),
            ModeloProducto(
                nombre="Rubor en Crema",
                marca="Rare Beauty",
                categoria="Rubor",
                tono="Rosado",
                tipo_piel="Seca",
                precio=18.00,
                stock=12,
                descripcion="Rubor cremoso que da un acabado natural y luminoso.",
            ),
            ModeloProducto(
                nombre="Iluminador Liquido",
                marca="Fenty Beauty",
                categoria="Iluminador",
                tono="Dorado",
                tipo_piel="Todo",
                precio=22.00,
                stock=8,
                descripcion="Iluminador liquido con brillo intenso para resaltar el rostro.",
            ),
            ModeloProducto(
                nombre="Delineador Liquido",
                marca="NYX",
                categoria="Delineador",
                tono="Negro",
                tipo_piel="Todo",
                precio=7.99,
                stock=40,
                descripcion="Delineador de alta precision y larga duracion.",
            ),
        ]

        sesion.add_all(catalogo_inicial)
        sesion.commit()

    except Exception as e:
        sesion.rollback()
        raise RuntimeError(f"Error cargando productos iniciales: {str(e)}") from e