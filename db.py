import os                       # para leer la contraseña del entorno
import mysql.connector          # permite que Python hable con MySQL
from dotenv import load_dotenv  # lee el archivo .env

load_dotenv()  # carga DB_PASSWORD desde .env (si existe)


def conectar():
    """Devuelve una conexión nueva a la base de datos 'asistencia'.
    Quien la use debe cerrarla con conn.close() al terminar."""
    return mysql.connector.connect(
        host="127.0.0.1",
        user="root",
        password=os.environ["DB_PASSWORD"],  # la contraseña nunca va escrita aquí
        database="asistencia",
    )