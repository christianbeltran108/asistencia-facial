import os
import urllib.error
import urllib.request   # descarga archivos de internet (viene con Python)

CARPETA = "models"

# nombre del archivo: (dirección de descarga, tamaño mínimo esperado en bytes)
# El tamaño mínimo sirve para detectar descargas incompletas o páginas de error
MODELOS = {
    "face_detection_yunet_2023mar.onnx": (
        "https://huggingface.co/opencv/opencv_zoo/resolve/main/models/"
        "face_detection_yunet/face_detection_yunet_2023mar.onnx",
        100_000,
    ),
    "face_recognition_sface_2021dec.onnx": (
        "https://huggingface.co/opencv/face_recognition_sface/resolve/main/"
        "face_recognition_sface_2021dec.onnx",
        30_000_000,
    ),
}


def descargar():
    os.makedirs(CARPETA, exist_ok=True)   # crea la carpeta si no existe

    for nombre, (url, tamano_minimo) in MODELOS.items():
        destino = os.path.join(CARPETA, nombre)

        # Si ya está descargado y completo, no se vuelve a bajar
        if os.path.isfile(destino) and os.path.getsize(destino) >= tamano_minimo:
            print(f"Ya existe: {nombre}")
            continue

        print(f"Descargando {nombre} ...")
        try:
            urllib.request.urlretrieve(url, destino)
        except urllib.error.URLError as e:
            raise SystemExit(f"No se pudo descargar {nombre}: {e}")

        # Comprobar que el archivo llegó completo
        if os.path.getsize(destino) < tamano_minimo:
            os.remove(destino)            # se borra para no dejar un archivo roto
            raise SystemExit(f"{nombre} quedó incompleto. Vuelve a intentarlo.")
        print(f"Listo: {destino}")


if __name__ == "__main__":
    descargar()