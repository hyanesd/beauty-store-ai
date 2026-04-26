# Beauty Store AI - Tienda de Maquillaje con Asistente Inteligente

API REST para una tienda de productos de belleza con **BeautyBot**, un asistente de IA conversacional
experto en maquillaje y cuidado de la piel potenciado por **Google Gemini AI**, construida con **Clean Architecture**.

---

## Características

- **Catálogo de Productos**: Gestión completa con filtros por categoría, tipo de piel y tono
- **Compra de Productos**: Endpoint de compra que reduce el stock automáticamente
- **Chat con BeautyBot**: Asistente IA con memoria conversacional usando Google Gemini
- **Fallback de Modelos**: Si un modelo de Gemini falla, prueba automáticamente con el siguiente
- **Clean Architecture**: 3 capas bien separadas (Domain, Application, Infrastructure)
- **Documentación Automática**: Swagger UI en `/docs`
- **Docker**: Containerización lista para usar
- **Base de Datos**: SQLite con 8 productos de maquillaje precargados

---

## Tecnologías

| Tecnología | Versión | Uso |
|---|---|---|
| FastAPI | 0.104.1 | Framework web REST |
| SQLAlchemy | 2.0.23 | ORM y base de datos |
| SQLite | - | Base de datos |
| Google Gemini | 0.3.2 | IA conversacional |
| Pydantic | 2.5.0 | Validación de datos |
| Docker | - | Containerización |
| Pytest | 7.4.3 | Tests unitarios |

---

## Arquitectura

```
INFRASTRUCTURE LAYER
  main.py (FastAPI)
  repositorio_productos.py / repositorio_chat.py
  gemini_service.py (Google Gemini AI)
        |
        v  Inyección de Dependencias
APPLICATION LAYER
  servicio_productos.py
  servicio_chat.py
  dtos.py
        |
        v  Entidades del Dominio
DOMAIN LAYER (Lógica de Negocio Pura)
  entidades.py (ProductoMaquillaje, MensajeChat, ContextoChat)
  repositorios.py (IRepositorioProductos, IRepositorioChat)
  excepciones.py
```

---

## Estructura del Proyecto

```
beauty-store-ai/
├── src/
│   ├── config.py
│   ├── domain/
│   │   ├── entidades.py         # ProductoMaquillaje, MensajeChat, ContextoChat
│   │   ├── repositorios.py      # IRepositorioProductos, IRepositorioChat
│   │   └── excepciones.py       # ProductoNoEncontrado, DatosProductoInvalidos...
│   ├── application/
│   │   ├── dtos.py              # ProductoDTO, SolicitudChatDTO, VentaDTO...
│   │   ├── servicio_productos.py
│   │   └── servicio_chat.py
│   └── infrastructure/
│       ├── api/main.py          # Endpoints FastAPI
│       ├── db/
│       │   ├── base_datos.py    # Config SQLAlchemy
│       │   ├── modelos.py       # Modelos ORM
│       │   └── datos_iniciales.py
│       ├── repositories/
│       │   ├── repositorio_productos.py
│       │   └── repositorio_chat.py
│       └── llm_providers/
│           └── gemini_service.py
├── tests/
│   └── test_gemini.py
├── evidencias/
├── .env.example
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

---

## Instalación y Uso

### Prerrequisitos

- Python 3.11+
- Docker y Docker Compose
- API Key de Google Gemini (gratis en https://aistudio.google.com/app/apikey)

### 1. Clonar el repositorio

```bash
git clone https://github.com/tu-usuario/beauty-store-ai.git
cd beauty-store-ai
```

### 2. Configurar variables de entorno

```bash
cp .env.example .env
```

Editar `.env` y agregar tu GEMINI_API_KEY:

```
GEMINI_API_KEY=AIzaSy...tu_key_real...
DATABASE_URL=sqlite:///./data/beauty-store.db
ENVIRONMENT=development
```

### 3. Ejecutar con Docker

```bash
docker-compose up --build
```

- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs

---

## Endpoints

### Productos

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/productos` | Catálogo completo |
| GET | `/productos/disponibles` | Solo productos con stock |
| GET | `/productos/{id}` | Detalle de un producto |
| POST | `/productos/{id}/comprar` | Comprar (reduce stock) |

### Chat con BeautyBot

| Método | Endpoint | Descripción |
|---|---|---|
| POST | `/chat` | Enviar mensaje a BeautyBot |
| GET | `/chat/historial/{sesion_id}` | Ver historial |
| DELETE | `/chat/historial/{sesion_id}` | Limpiar historial |

### General

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/` | Info de la API |
| GET | `/health` | Estado del servicio |

---

## Ejemplos de Uso

### Listar catálogo

```bash
curl http://localhost:8000/productos
curl http://localhost:8000/productos?categoria=Base
curl http://localhost:8000/productos?tipo_piel=Grasa
curl http://localhost:8000/productos?tono=Claro
```

### Comprar un producto

```bash
curl -X POST http://localhost:8000/productos/1/comprar \
  -H "Content-Type: application/json" \
  -d '{"cantidad": 1}'
```

Respuesta:

```json
{
  "producto_id": 1,
  "nombre": "Base Fit Me",
  "cantidad_vendida": 1,
  "stock_restante": 19,
  "mensaje": "Compra exitosa. Se vendieron 1 unidad(es) de 'Base Fit Me'. Stock restante: 19."
}
```

### Chatear con BeautyBot

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"sesion_id": "cliente_001", "mensaje": "Busco una base para piel grasa de tono claro"}'
```

### Ver historial de conversación

```bash
curl http://localhost:8000/chat/historial/cliente_001
```

---

## Tests

```bash
# Tests específico
pytest tests/test_gemini.py -v
```

---

## Docker

```bash
docker-compose up --build    # Construir y levantar
docker-compose up -d         # En segundo plano
docker-compose logs -f       # Ver logs
docker-compose down          # Detener
```

---

## Catálogo Inicial

La base de datos se inicializa con 8 productos de maquillaje:

| Nombre | Marca | Categoría | Tipo de Piel | Tono | Precio |
|---|---|---|---|---|---|
| Base Fit Me | Maybelline | Base | Grasa | Claro | $12.99 |
| Labial Matte Ink | Maybelline | Labial | Todo | Rojo | $9.99 |
| Corrector Instant Age Rewind | Maybelline | Corrector | Seca | Medio | $10.50 |
| Polvo Compacto Fit Me | Maybelline | Polvo | Mixta | Claro | $11.00 |
| Paleta de Sombras Nude | Huda Beauty | Sombras | Todo | Neutro | $35.00 |
| Rubor en Crema | Rare Beauty | Rubor | Seca | Rosado | $18.00 |
| Iluminador Líquido | Fenty Beauty | Iluminador | Todo | Dorado | $22.00 |
| Delineador Líquido | NYX | Delineador | Todo | Negro | $7.99 |

---

## Autor
Hellen Yanes Doria - Universidad EAFIT
Taller: Construcción de E-commerce con Chat IA