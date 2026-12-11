from datetime import date   # para saber la fecha de hoy

import pandas as pd         # arma tablas de datos y las exporta a Excel
from db import conectar     # la misma conexión que usa la API


def generar_reporte(dia=None):
    """Genera un Excel con las asistencias de un día (por defecto, hoy)."""
    dia = dia or date.today()  # si no se indica día, usa el de hoy

    conn = conectar()  # 1. Conectarse a la base de datos
    try:
        cur = conn.cursor()

        # 2. Llamar al procedimiento almacenado
        cur.callproc("reporte_asistencias", [dia])

        # 3. Los resultados de un procedimiento se recogen con stored_results()
        filas = []
        for resultado in cur.stored_results():
            filas = resultado.fetchall()
    finally:
        conn.close()  # se cierra siempre, haya error o no

    # 4. Convertir las filas en una tabla de pandas con nombres de columna
    df = pd.DataFrame(filas, columns=["Nombre", "Fecha y hora"])

    # 5. Guardar la tabla en Excel (sin la columna de índice)
    archivo = f"reporte_asistencia_{dia}.xlsx"
    df.to_excel(archivo, index=False)
    print(f"Reporte generado: {archivo} ({len(df)} registros)")


# Solo se ejecuta al correr "python reporte.py" directamente
if __name__ == "__main__":
    generar_reporte()