# App Ignite

Aplicación web para evaluar la excelencia operativa de las áreas de un supermercado
mediante listas de verificación y un dashboard de indicadores.

## Cómo funciona

1. El administrador crea una **plantilla** (por ejemplo "Excelencia operativa").
2. La plantilla tiene **áreas** (Cajas, Carnes, Mercancía general...).
3. Cada área tiene sus **preguntas** (Cajas: "¿Las áreas están limpias?", Carnes: "¿La vitrina tiene buena temperatura?"...).
4. El administrador **asigna la plantilla a los usuarios** (encargados) que deben realizarla.
5. El encargado abre su evaluación y responde cada pregunta con **Sí** o **No**.
6. Al finalizar se calcula el resultado (Sí ÷ total de preguntas × 100) y se guarda en el historial.
7. El administrador ve el cumplimiento por área, por sucursal y su evolución en el dashboard.

Más adelante se pueden registrar otras plantillas con otro nombre y asignarlas a otros usuarios.

Proyecto final · Lenguaje de Programación · Arquitectura de **microservicios** con **Docker Compose**.

## Cómo ejecutarlo (Linux)

Requisitos: Docker y el plugin Docker Compose.

```bash
cd app-ignite
docker compose up --build -d       # construye y levanta todo
docker compose ps                  # verifica que los 6 contenedores estén "running"
```

Abre **http://localhost:8080**

Para llenar el dashboard con evaluaciones de ejemplo (opcional, usa solo Python estándar):

```bash
python3 scripts/seed_demo.py
```

Otros comandos útiles:

```bash
docker compose logs -f evaluaciones   # ver el log de un servicio
docker compose down                   # detener (conserva los datos)
docker compose down -v                # detener y borrar la base de datos
```

## Usuarios de prueba

| Rol           | Usuario     | Contraseña     |
|---------------|-------------|----------------|
| Administrador | admin       | Admin123       |
| Encargado     | encargado   | Encargado123   |
| Encargado     | carlos      | Encargado123   |

El inicio de sesión se hace con **usuario y contraseña**. Tras 5 intentos fallidos la cuenta
se bloquea y el administrador puede desbloquearla desde la pantalla de usuarios.

## Arquitectura

```
Navegador ──► Gateway (nginx :8080) ──┬─► usuarios      ──► db_usuarios
 HTML/CSS/JS   sirve la web y enruta  ├─► plantillas    ──► db_plantillas
                                      ├─► evaluaciones  ──► db_evaluaciones
                                      └─► indicadores   (sin BD: consulta a evaluaciones)
                       PostgreSQL (un contenedor, una base por servicio)
```

| Servicio       | Responsabilidad                                                  | Requerimientos        |
|----------------|------------------------------------------------------------------|-----------------------|
| `usuarios`     | Usuarios, roles, sucursales, login (JWT)                         | RF-01, RF-02          |
| `plantillas`   | Plantillas, áreas, preguntas y asignación a usuarios             | RF-03 a RF-06         |
| `evaluaciones` | Realizar evaluación, respuestas, cálculo, historial, trazabilidad| RF-07 a RF-12, RF-15  |
| `indicadores`  | Cumplimiento por área/sucursal, tendencia, niveles               | RF-13, RF-14          |

- Comunicación entre servicios: **REST/HTTP** (`evaluaciones → plantillas`, `indicadores → evaluaciones`).
- Autenticación: el servicio de usuarios emite un token **JWT**; los demás lo validan con la misma clave (`JWT_SECRET`).
- Documentación interactiva (Swagger) de cada servicio: `/docs/usuarios`, `/docs/plantillas`, `/docs/evaluaciones`, `/docs/indicadores`.

## Tecnologías

- Python 3.12 con **FastAPI** (asíncrono) y pydantic v2.
- PostgreSQL 16 con **SQLAlchemy Core** (`Table`/`MetaData`), `databases` y `asyncpg`.
- Contraseñas con **argon2** y sesiones con **JWT** (`pyjwt`).
- Configuración con `python-decouple` (archivo `app/.env` o variables de entorno).
- Llamadas entre servicios con `httpx` (asíncrono).
- Frontend en HTML, CSS y JavaScript puro (Chart.js incluido en `frontend/vendor`).

## Reglas de negocio implementadas

- Solo usuarios autenticados usan el sistema; las funciones dependen del rol (RN-01, RN-02).
- Solo el administrador crea y modifica plantillas, preguntas y usuarios (RN-03).
- Cada pregunta pertenece a un área y cada área a una plantilla (RN-04, RN-05).
- El encargado solo ve y realiza las plantillas que el administrador le asignó.
- Una evaluación usa una plantilla activa asignada al usuario y guarda **una copia** de sus áreas y preguntas (RN-06, RN-07, RN-12).
- Cada pregunta se responde con Sí o No. Resultado = respuestas "Sí" ÷ total de preguntas × 100 (RN-08).
  Niveles: Excelente ≥ 90 · Bueno ≥ 75 · Regular ≥ 60 · Deficiente < 60.
- Una evaluación finalizada no se puede modificar y queda en el historial (RN-09, RN-10).
- Los indicadores se calculan solo con evaluaciones finalizadas (RN-11).

## Estructura

Cada microservicio sigue la misma organización del laboratorio (`app/` con `models`, `routers`, `schemas`, `security`, `.env` y `database.py`):

```
app-ignite/
├── docker-compose.yml
├── db/init.sql                    # crea una base de datos por servicio
├── gateway/nginx.conf             # API Gateway
├── frontend/                      # HTML5 / CSS3 / JavaScript (+ Chart.js local)
│   ├── index.html                 # login
│   ├── app.html                   # aplicación (sidebar + vistas)
│   ├── css/styles.css
│   └── js/ (api.js, ui.js, app.js, login.js, vistas/*.js)
├── services/
│   ├── usuarios/
│   │   ├── Dockerfile
│   │   ├── requirements.txt
│   │   └── app/
│   │       ├── .env
│   │       ├── database.py        # conexión a PostgreSQL
│   │       ├── main.py            # crea la app FastAPI y registra los routers
│   │       ├── seed.py            # datos iniciales
│   │       ├── consultas.py       # consultas reutilizables
│   │       ├── models/            # rol.py, sucursal.py, usuario.py, auditoria.py
│   │       ├── routers/           # auth.py, usuarios.py, sucursales.py
│   │       ├── schemas/           # auth.py, token.py, usuario.py, sucursal.py
│   │       └── security/          # password.py, token.py (JWT)
│   ├── plantillas/                # models: plantilla, area, pregunta, asignacion
│   │                              # routers: plantillas, areas, preguntas
│   ├── evaluaciones/              # models: evaluacion, respuesta
│   │                              # routers: evaluaciones · clients/plantillas.py · reglas.py
│   └── indicadores/               # sin base de datos (sin models ni database.py)
│                                  # routers: indicadores · clients/evaluaciones.py · calculos.py
└── scripts/seed_demo.py           # datos de ejemplo
```

## Ejecutar un servicio sin Docker (opcional, para desarrollo)

Con PostgreSQL corriendo en `localhost` y las bases creadas con `db/init.sql`:

```bash
cd services/usuarios
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --port 8001      # Swagger en http://localhost:8001/docs/usuarios
```

Cada servicio lee su configuración de `app/.env` (`DATABASE_USER`, `DATABASE_PASSWORD`, `DATABASE_HOST`,
`DATABASE_PORT`, `DATABASE_NAME`, `JWT_SECRET`); con Docker Compose esas variables se sobrescriben.
El servicio `indicadores` no usa base de datos: solo necesita `JWT_SECRET` y `EVALUACIONES_URL`.
Al iniciar, cada servicio crea sus tablas y carga los datos iniciales (`seed.py`) si están vacías.

## Configuración

La clave JWT se puede cambiar con la variable `JWT_SECRET` (archivo `.env` junto al `docker-compose.yml`, y debe ser la misma en todos los servicios):

```bash
echo "JWT_SECRET=mi-clave-segura" > .env
```

Los archivos `app/.env` incluyen una clave de desarrollo; cámbiala si el sistema se expone fuera de una prueba local.
