# Usa una imagen oficial de Python
FROM python:3.10-slim

# Establece el directorio de trabajo
WORKDIR /app

# Copia los archivos del proyecto al contenedor
COPY server.py . 

# Instala las dependencias necesarias
RUN pip install fastapi uvicorn

# Expone el puerto 8000
EXPOSE 8000

# Comando para ejecutar el servidor
CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8000"]