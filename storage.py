from pathlib import Path
from datetime import datetime
import pandas as pd


CARPETA_DATOS = Path(__file__).resolve().parent

COLUMNAS = {
    "users.parquet": [
        "id",
        "nombre",
        "correo",
        "descripcion",
        "fecha_registro",
        "contrasena_hash",
        "salt"
    ],
    "posts.parquet": [
        "id",
        "usuario_id",
        "texto",
        "fecha"
    ],
    "comments.parquet": [
        "id",
        "publicacion_id",
        "usuario_id",
        "texto",
        "fecha"
    ],
    "interactions.parquet": [
        "id",
        "usuario_id",
        "tipo",
        "objetivo_id",
        "fecha"
    ]
}


def obtener_ruta(nombre_archivo):
    if nombre_archivo not in COLUMNAS:
        raise ValueError("Nombre de archivo Parquet no valido.")

    return CARPETA_DATOS / nombre_archivo


def inicializar_archivos():
    for nombre_archivo, columnas in COLUMNAS.items():
        ruta = obtener_ruta(nombre_archivo)

        if not ruta.exists():
            datos = pd.DataFrame({
                columna: pd.Series(dtype="string")
                for columna in columnas
            })

            datos.to_parquet(ruta, index=False)


def ahora():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def leer_datos(nombre_archivo):
    ruta = obtener_ruta(nombre_archivo)

    if not ruta.exists():
        inicializar_archivos()

    tabla = pd.read_parquet(ruta)
    tabla = tabla.reindex(columns=COLUMNAS[nombre_archivo])

    registros = []

    for registro in tabla.to_dict(orient="records"):
        fila = {}

        for columna, valor in registro.items():
            if pd.isna(valor):
                fila[columna] = ""
            else:
                fila[columna] = str(valor)

        registros.append(fila)

    return registros


def guardar_datos(nombre_archivo, datos):
    ruta = obtener_ruta(nombre_archivo)

    if not isinstance(datos, list):
        raise TypeError("Los datos deben enviarse como una lista de diccionarios.")

    tabla = pd.DataFrame(datos)

    for columna in COLUMNAS[nombre_archivo]:
        if columna not in tabla.columns:
            tabla[columna] = ""

    tabla = tabla[COLUMNAS[nombre_archivo]]
    tabla = tabla.fillna("").astype("string")

    tabla.to_parquet(ruta, index=False)


def agregar_dato(nombre_archivo, nuevo_dato):
    if not isinstance(nuevo_dato, dict):
        raise TypeError("El nuevo dato debe ser un diccionario.")

    datos = leer_datos(nombre_archivo)
    datos.append(nuevo_dato)

    guardar_datos(nombre_archivo, datos)


def siguiente_id(nombre_archivo):
    registros = leer_datos(nombre_archivo)
    mayor_id = 0

    for registro in registros:
        identificador = registro.get("id", "")

        if identificador.isdigit():
            numero = int(identificador)

            if numero > mayor_id:
                mayor_id = numero

    return str(mayor_id + 1)


if __name__ == "__main__":
    inicializar_archivos()
    print("Archivos Parquet inicializados correctamente.")
