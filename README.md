# Backend: S2G Energy - API de Gestión de Estaciones de Carga

## Descripción del Proyecto

Este repositorio contiene el backend para la prueba técnica de Full-Stack Developer para S2G Energy. La API, construida con FastAPI, gestiona estaciones de carga de vehículos eléctricos y proporciona datos para visualizaciones en tiempo real.

## Requerimientos

- Docker y Docker Compose
- Python 3.9+
- Una conexión a la base de datos de PostgreSQL

## Estructura del Proyecto
/backend
├── database.py
├── main.py
├── models.py
├── schemas.py
├── initial_data.py
└── requirements.txt

## Configuración y Ejecución

1.  **Clonar el repositorio**:
    ```bash
    git clone [https://github.com/tu_usuario/s2g-energy-backend.git](https://github.com/tu_usuario/s2g-energy-backend.git)
    cd s2g-energy-backend
    ```
2.  **Iniciar los servicios con Docker Compose**:
    ```bash
    # Desde la carpeta raíz del proyecto (s2g_energy)
    docker-compose up --build
    ```
    Esto levantará el servidor de la API en el puerto `8000` y la base de datos en el puerto `5432`.

3.  **Poblar la base de datos (Opcional)**:
    Si la base de datos está vacía, puedes cargar datos de ejemplo con el script proporcionado.
    ```bash
    docker-compose exec backend python initial_data.py
    ```

## Endpoints de la API

* **`POST /token`**: `[Auth]` Obtiene el token de autenticación.
* **`POST /stations/`**: `[Auth]` Registra una nueva estación.
* **`GET /stations/`**: `[Auth]` Obtiene la lista de estaciones.
* **`PUT /stations/{station_id}`**: `[Auth]` Actualiza el estado de una estación.
* **`GET /data/visualizations/`**: `[Auth]` Proporciona datos para gráficas con filtros.
* **`POST /stations/{station_id}/schedule_status_change`**: `[Auth]` Programa un cambio de estado.

## Origen de los Datos

Los datos utilizados para la prueba son datos ficticios generados para este proyecto y se encuentran en el archivo `initial_data.py`.