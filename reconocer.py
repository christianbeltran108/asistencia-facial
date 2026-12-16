import json
import os
import urllib.error
import urllib.request
from time import time

import cv2 as cv

from db import conectar
from seguridad import descifrar_vector

# --- Configuración ---
DETECTOR = 'models/face_detection_yunet_2023mar.onnx'
RECONOCEDOR = 'models/face_recognition_sface_2021dec.onnx'
INDICE_CAMARA = 2
API_URL = 'http://127.0.0.1:5000/asistencia'  # El API, ejecutar siempre app.py
UMBRAL = 0.363    # Es el puntaje minimo que utilizo para aceptar a alguien, este se ajusta haciendo prueba y error
ESPERA = 300      # segundos antes de volver a registrar a la misma persona


def cargar_rostros():
    # Lee los vectores que guardamos en la base de datos y lo descifra
    # Devuelve (persona_id, nombre, vector).
    conn = conectar()
    try:
        cur = conn.cursor()
        cur.callproc('obtener_rostros')
        filas = []
        for resultado in cur.stored_results():
            filas = resultado.fetchall()
    finally:
        conn.close()
    # MYSQL entrega el dato como bytearray y hacemos la conversion de ese dato a bytes para que Fernet lo tome
    return [(pid, nombre, descifrar_vector(bytes(emb))) for pid, nombre, emb in filas]


def enviar_asistencia(persona_id):
    # Llama al endpoint de la API
    # Devuelve True si se registró
    datos = json.dumps({'persona_id': persona_id}).encode()
    peticion = urllib.request.Request(
        API_URL, data=datos, headers={'Content-Type': 'application/json'}, method='POST')
    try:
        with urllib.request.urlopen(peticion, timeout=5) as respuesta:
            return respuesta.status == 201      # 201 = creado
    except urllib.error.URLError as e:
        print(f'No se pudo contactar la API: {e}')
        return False


def main():
    for ruta in (DETECTOR, RECONOCEDOR):
        if not os.path.isfile(ruta):
            raise SystemExit(f'Falta el modelo: {ruta}')

    conocidos = cargar_rostros()
    if not conocidos:
        raise SystemExit('No hay rostros registrados. Ejecuta primero registro.py')
    print(f'{len(conocidos)} vectores cargados.')

    detector = cv.FaceDetectorYN.create(DETECTOR, '', (320, 320), 0.9, 0.3, 5000)
    reconocedor = cv.FaceRecognizerSF.create(RECONOCEDOR, '')
    camara = cv.VideoCapture(INDICE_CAMARA)
    ultimo_registro = {}     # persona_id -> hora del último registro (para no repetir)

    while True:
        ok, frame = camara.read()
        if not ok:
            break

        alto, ancho = frame.shape[:2]
        detector.setInputSize((ancho, alto))
        _, caras = detector.detect(frame)

        if caras is not None:
            for cara in caras: 
            
                x, y, w, h = cara[:4].astype(int)
                # Para cada cara, alignCrop la endereza y feature la convierte en un vector.
                vector = reconocedor.feature(reconocedor.alignCrop(frame, cara)) 

                # Comparar contra todos los vectores guardados y quedarse con el más parecido
                mejor_puntaje, mejor_id, mejor_nombre = -1.0, None, ''
                for pid, nombre, guardado in conocidos:
                    puntaje = reconocedor.match(vector, guardado)   # coseno: más alto = más parecido
                    if puntaje > mejor_puntaje:
                        mejor_puntaje, mejor_id, mejor_nombre = puntaje, pid, nombre

                # Si el mejor puntaje supera el UMBRAL, es esa persona, rectángulo verde y su nombre
                if mejor_puntaje >= UMBRAL:
                    texto, color = f'{mejor_nombre} ({mejor_puntaje:.2f})', (0, 255, 0)
                    # Registrar asistencia solo si pasó el tiempo de espera
                    if time() - ultimo_registro.get(mejor_id, 0) >= ESPERA:
                        if enviar_asistencia(mejor_id):
                            ultimo_registro[mejor_id] = time()
                            print(f'Asistencia registrada: {mejor_nombre}')
                else:
                    # Si no, es "Desconocido" en rojo
                    texto, color = f'Desconocido ({mejor_puntaje:.2f})', (0, 0, 255)

                # Dibuja el rectángulo y el texto
                cv.rectangle(frame, (x, y), (x + w, y + h), color, 2)
                cv.putText(frame, texto, (x, y - 10), cv.FONT_HERSHEY_SIMPLEX,
                        0.7, color, 2, cv.LINE_AA)

        # Muestra la ventana, y q sale.
        cv.imshow('Reconocimiento', frame)
        if cv.waitKey(1) & 0xFF == ord('q'):
            break

    camara.release()
    cv.destroyAllWindows()


if __name__ == '__main__':
    main()
