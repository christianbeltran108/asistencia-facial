import os
from dotenv import load_dotenv
from flask import Flask, request, jsonify
import mysql.connector

load_dotenv()          # lee el archivo .env y carga DB_PASSWORD
app = Flask(__name__)  # crea la aplicación (el "servidor")

def conectar():
    return mysql.connector.connect(
        host="127.0.0.1",
        user="root",
        password=os.environ["DB_PASSWORD"],
        database="asistencia",
    )

@app.post("/asistencia")   # define el endpoint
def registrar():
    datos = request.get_json(silent=True) or {}
    persona_id = datos.get("persona_id")
    if not isinstance(persona_id, int):
        return jsonify(error="persona_id debe ser un número"), 400

    conn = None
    try:
        conn = conectar()
        cur = conn.cursor()
        cur.callproc("registrar_asistencia", [persona_id])
        conn.commit()
    except mysql.connector.Error as e:
        return jsonify(error=str(e)), 500
    finally:
        if conn:
            conn.close()
    return jsonify(mensaje="Asistencia registrada"), 201

if __name__ == "__main__":
    app.run(debug=True)