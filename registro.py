import os
import sys

import cv2 as cv                 # OpenCV: cámara, detector y reconocedor de caras
import mysql.connector

from db import conectar          # la misma conexión que usan app.py y reporte.py
from seguridad import cifrar_vector   # cifra cada vector antes de guardarlo

# --- Configuración: se cambia aquí, no en medio del código ---
# Ajusta los nombres si los archivos que descargaste se llaman distinto
DETECTOR = 'models/face_detection_yunet_2023mar.onnx'       # encuentra caras
RECONOCEDOR = 'models/face_recognition_sface_2021dec.onnx'  # convierte una cara en 128 números
INDICE_CAMARA = 2                # 2 utilizo la camara de mi celular
MUESTRAS = 5                     # cuántas fotos se guardan por persona


def main():
    # 1. Se lee el ID de la persona que escribimos en la terminal
    if len(sys.argv) != 2 or not sys.argv[1].isdigit():
        raise SystemExit('Uso: python registro.py <persona_id>')
    persona_id = int(sys.argv[1])

    # 2. Comprobar que los modelos existen antes de abrir la cámara
    for ruta in (DETECTOR, RECONOCEDOR):
        if not os.path.exists(ruta):
            raise SystemExit(f'Falta el modelo: {ruta}')

    # 3. Cargar los dos modelos. 
    #    Los números son: confianza mínima (0.9),
    #    umbral para descartar cajas repetidas (0.3) 
    #    El máximo de candidatos 5000
    detector = cv.FaceDetectorYN.create(DETECTOR, '', (320, 320), 0.9, 0.3, 5000)
    reconocedor = cv.FaceRecognizerSF.create(RECONOCEDOR, '')

    # Iniciamos el funcionamiento de la Camara
    camara = cv.VideoCapture(INDICE_CAMARA)
    vectores = []                # aquí se acumulan los vectores de cada foto

    while len(vectores) < MUESTRAS:
        ok, frame = camara.read() 
        if not ok:                # Si falla, se sale
            break

        # El detector necesita saber el tamaño real de la imagen
        alto, ancho = frame.shape[:2]
        detector.setInputSize((ancho, alto))
        _, caras = detector.detect(frame)       # devuelve las caras encontradas o None si no encuentra ninguna

        # Solo se permite capturar con exactamente UNA cara en pantalla
        una_cara = caras is not None and len(caras) == 1

        # Se dibuja sobre una COPIA, para no contaminar la imagen que se procesa
        vista = frame.copy()
        if una_cara:
            # Si detecta una cara entramos, y dibujamos el rectangulo en la cara y con espacio capturamos caputamos las muestras
            x, y, w, h = caras[0][:4].astype(int)
            cv.rectangle(vista, (x, y), (x + w, y + h), (0, 255, 0), 2)
            mensaje = f'ESPACIO para capturar ({len(vectores)}/{MUESTRAS})'
        else:
            # Si no hay ninguna cara, o hay más de una, se avisa que debe verse exactamente una
            mensaje = 'Debe verse exactamente una cara'
        cv.putText(vista, mensaje, (10, 30), cv.FONT_HERSHEY_SIMPLEX,
                   0.7, (0, 255, 0), 2, cv.LINE_AA)
        cv.imshow('Registro de rostro', vista)

        tecla = cv.waitKey(1) & 0xFF           
        if tecla == ord('q'):                   # salir sin guardar
            break
        if tecla == 32 and una_cara:            # 32 = barra espaciadora
            alineada = reconocedor.alignCrop(frame, caras[0])    # endereza y recorta la cara
            vectores.append(reconocedor.feature(alineada))       # la convierte en números

    camara.release()
    cv.destroyAllWindows()

    if len(vectores) < MUESTRAS:
        print('Registro cancelado: no se guardó nada.')
        return

    # 4. Guardar los vectores llamando al procedimiento almacenado
    conn = None
    try:
        conn = conectar()
        cur = conn.cursor()
        for v in vectores:
            # El vector se CIFRA antes de salir de Python: en la base de datos
            # solo queda texto ilegible sin la clave
            cur.callproc('guardar_rostro', [persona_id, cifrar_vector(v)])
        conn.commit()                           # sin commit no queda guardado
        print(f'Listo: {MUESTRAS} rostros guardados para la persona {persona_id}.')
    except mysql.connector.Error as e:
        print(f'Error de base de datos: {e}')
    finally:
        if conn:
            conn.close()


if __name__ == '__main__':
    main()