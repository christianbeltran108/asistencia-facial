# Asistencia Facial

API en Flask y MySQL para registrar asistencias. El reconocimiento facial está en desarrollo.

## Qué hace
- Recibe una petición POST con el id de una persona.
- Llama al procedimiento almacenado `registrar_asistencia` en MySQL.
- Responde con códigos HTTP (201 si guarda, 400 si el dato es inválido, 500 si falla la base de datos).

## Tecnologías
Python, Flask, MySQL, procedimientos almacenados.

## Cómo ejecutarlo
1. Crea la base de datos: ejecuta `schema.sql` en MySQL.
2. Instala las dependencias: `pip install -r requirements.txt`
3. Define la contraseña de MySQL: `$env:DB_PASSWORD='tu_contraseña'`
4. Arranca: `python app.py`
5. Prueba:
   `Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/asistencia -ContentType "application/json" -Body '{"persona_id":1}'`

## Próximos pasos
- Robot en Python que genere un reporte diario en Excel.
- Reconocimiento facial con cámara.