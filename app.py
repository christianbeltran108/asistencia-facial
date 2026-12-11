from flask import Flask, request, jsonify
import mysql.connector
from db import conectar  # importamos la función desde db.py

app = Flask(__name__)  # crea la aplicación (el servidor)


@app.post("/asistencia")  # define el endpoint: POST a /asistencia
def registrar():
    # 1. Leer el JSON que manda el cliente, por ejemplo {"persona_id": 1}
    datos = request.get_json(silent=True) or {}
    persona_id = datos.get("persona_id")

    # 2. Validar: nunca confíes en lo que te mandan. 400 = error del cliente
    if not isinstance(persona_id, int):
        return jsonify(error="persona_id debe ser un número"), 400

    conn = None
    try:
        # 3. Conectar y llamar al procedimiento almacenado
        conn = conectar()
        cur = conn.cursor()
        cur.callproc("registrar_asistencia", [persona_id])
        conn.commit()  # sin commit los cambios no quedan guardados
    except mysql.connector.Error as e:
        return jsonify(error=str(e)), 500  # 500 = error del servidor
    finally:
        if conn:
            conn.close()  # se cierra siempre, haya error o no
    return jsonify(mensaje="Asistencia registrada"), 201  # 201 = creado


if __name__ == "__main__":
    app.run(debug=True)