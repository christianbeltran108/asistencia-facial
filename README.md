# Asistencia Facial

Sistema de asistencia que reconoce rostros con la cámara y registra la entrada en MySQL a través de una API. 
Este es un proyecto de práctica: una prueba de concepto, no un producto terminado.

## Cómo funciona

1. `registro.py` toma 5 fotos de una persona con la cámara, convierte cada cara en un vector de 128 números, lo cifra y lo guarda en MySQL.
2. `reconocer.py` abre la cámara, compara cada cara con los vectores guardados y, si el parecido supera el umbral, llama a la API.
3. `app.py` (API en Flask) recibe el id de la persona y registra la asistencia con un procedimiento almacenado.
4. `reporte.py` genera un Excel con las asistencias de un día.

## Tecnologías

Python, Flask, MySQL (procedimientos almacenados), OpenCV (detector YuNet y reconocedor SFace), pandas, cryptography (Fernet).

## Requisitos

- Python 3
- MySQL 8.0 o superior
- Una cámara (en el código, `INDICE_CAMARA` indica cuál usar; 0 suele ser la integrada o 1 y 2 camaras externas)

## Instalación (Windows, PowerShell)

1. Crea el entorno virtual e instala las dependencias:
   ```
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. Crea la base de datos ejecutando `schema.sql` en MySQL.
3. Crea un archivo `.env` en la carpeta del proyecto con dos líneas:
   ```
   DB_PASSWORD=tu_contraseña_de_mysql
   CLAVE_BIOMETRICA=una_clave_de_cifrado
   ```
   Para generar la clave:
   ```
   python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
   ```
   Guarda una copia de la clave: si se pierde, los vectores guardados no se pueden leer.
4. Descarga los modelos de OpenCV (se guardan en `models/`):
   ```
   python descargar_modelos.py
   ```

## Uso

1. Agrega una persona en MySQL: `INSERT INTO personas (nombre) VALUES ('Tu nombre');` y anota su `id`.
2. Registra su rostro: `python registro.py <id>` (ESPACIO para capturar, `q` para salir).
3. En una terminal, arranca la API: `python app.py`
4. En otra terminal, inicia el reconocimiento: `python reconocer.py`
5. Reporte del día en Excel: `python reporte.py`

## Seguridad y datos

- No se guardan fotos: solo vectores faciales, cifrados con Fernet antes de llegar a la base de datos.
- La contraseña y la clave de cifrado están en el `.env`, que no se sube al repositorio.
- El repositorio no incluye fotos, vectores ni modelos.
- Solo se ha probado con datos del autor (rostro propio). Los datos biométricos son datos sensibles; quien use este código es responsable de cumplir la normativa aplicable (en Colombia, la Ley 1581 de 2012) y de contar con la autorización de las personas.

## Limitaciones

- No tiene detección de suplantación: una foto en una pantalla podría pasar.
- El puntaje de parecido baja con gafas, gorra o poca luz. Registrar varias muestras en distintas condiciones ayuda.
- El umbral (`UMBRAL` en `reconocer.py`) se ajusta probando.

## Próximos pasos

- Esperar unos segundos antes de reintentar cuando la API no responde.
- Detección de suplantación (prueba de vida).

## Licencia

MIT