# Puzzle Server & Client

Este proyecto contiene un servidor FastAPI que entrega fragmentos de un puzzle y un cliente asíncrono que los recolecta y ensambla.

## Requisitos
- Docker
- Python 3.10+
- pip

## 1. Construir y correr el servidor con Docker

1. Construye la imagen Docker:
   ```bash
   docker build -t fastapi-server .
   ```
2. Ejecuta el contenedor exponiendo el puerto 8000:
   ```bash
   docker run -p 8000:8000 fastapi-server
   ```

El servidor estará disponible en `http://localhost:8000/fragment?id=1`.

## 2. Ejecutar el cliente

1. Instala las dependencias necesarias:
   ```bash
   pip install aiohttp
   ```
2. Ejecuta el cliente:
   ```bash
   python client.py
   ```

El cliente se conectará al servidor, recolectará los fragmentos y mostrará el mensaje ensamblado junto con el tiempo de ejecución.

## Notas
- Puedes modificar el puzzle en `server.py`.
- El cliente está optimizado para completar el puzzle en menos de un segundo.
- Si cambias el puerto o la URL del servidor, actualiza la variable `PUZZLE_URL` en `client.py`.
