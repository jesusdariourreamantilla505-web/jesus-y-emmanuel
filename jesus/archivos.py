import csv
from datetime import datetime
import json
from pathlib import Path

CAMPOS_PROMPTS = ("id", "titulo", "tema", "texto")


def asegurar_directorio_datos(directorio):
    """Crea la carpeta de datos si aun no existe."""
    try:
        Path(directorio).mkdir(parents=True, exist_ok=True)
    except OSError as error:
        print(f"Aviso: no se pudo verificar o crear la carpeta '{directorio}': {error}")


def cargar_criterios(ruta_criterios):
    """Carga criterios.json; si no existe o esta danado, avisa y retorna base vacia."""
    ruta = Path(ruta_criterios)
    datos_criterios = {}

    if not ruta.exists():
        print(f"Aviso: no se encontro '{ruta}'. Se continuara sin archivo de criterios.")
        return datos_criterios

    archivo = None
    try:
        archivo = open(ruta, mode="r", encoding="utf-8")
        contenido = json.load(archivo)
    except (OSError, json.JSONDecodeError) as error:
        print(f"Aviso: error al leer o parsear '{ruta}' (posible JSON danado): {error}")
    else:
        if isinstance(contenido, dict):
            datos_criterios = contenido
        else:
            print(f"Aviso: '{ruta}' no contiene un objeto JSON valido.")
    finally:
        if archivo is not None and not archivo.closed:
            archivo.close()

    return datos_criterios


def cargar_prompts_csv(ruta_csv):
    """Lee prompts.csv con delimitador ';', reporta filas incompletas y continua."""
    ruta = Path(ruta_csv)
    prompts = []

    if not ruta.exists():
        print(f"Aviso: '{ruta}' no existe. Se creara vacio.")
        guardar_prompts_csv(ruta, prompts)
        return prompts

    try:
        with open(ruta, mode="r", encoding="utf-8", newline="") as archivo:
            lector = csv.reader(archivo, delimiter=";")
            encabezado = next(lector, None)

            if encabezado is None:
                print(f"Aviso: '{ruta}' esta vacio.")
                return prompts

            for numero_fila, fila in enumerate(lector, start=2):
                # Ignora lineas completamente vacias
                if len(fila) == 0 or all(celda.strip() == "" for celda in fila):
                    continue

                if len(fila) < 4:
                    print(f"Fila {numero_fila} incompleta en '{ruta}' ({len(fila)} columnas). Se omite esta fila.")
                    continue

                id_prompt = fila[0].strip()
                titulo = fila[1].strip()
                tema = fila[2].strip()
                texto = ";".join(fila[3:]).strip()

                if not id_prompt or not titulo or not tema or not texto:
                    print(f"Fila {numero_fila} incompleta en '{ruta}' (campos vacios). Se omite esta fila.")
                    continue

                prompts.append(
                    {
                        "id": id_prompt,
                        "titulo": titulo,
                        "tema": tema,
                        "texto": texto,
                    }
                )
    except OSError as error:
        print(f"Aviso: no se pudo leer '{ruta}': {error}")
    except csv.Error as error:
        print(f"Aviso: error de formato CSV en '{ruta}': {error}")

    return prompts


def guardar_prompts_csv(ruta_csv, prompts):
    """Guarda la lista completa de prompts en CSV conservando cambios."""
    ruta = Path(ruta_csv)
    asegurar_directorio_datos(ruta.parent)

    try:
        with open(ruta, mode="w", encoding="utf-8", newline="") as archivo:
            escritor = csv.writer(archivo, delimiter=";", quoting=csv.QUOTE_MINIMAL)
            escritor.writerow(list(CAMPOS_PROMPTS))
            for prompt in prompts:
                escritor.writerow(
                    [
                        prompt.get("id", ""),
                        prompt.get("titulo", ""),
                        prompt.get("tema", ""),
                        prompt.get("texto", ""),
                    ]
                )
        return True
    except OSError as error:
        print(f"Error al guardar los prompts en '{ruta}': {error}")
        return False


def guardar_reporte_json(ruta_reporte, reporte_dict):
    """Exporta el diccionario de reporte a JSON."""
    ruta = Path(ruta_reporte)
    asegurar_directorio_datos(ruta.parent)

    try:
        with open(ruta, mode="w", encoding="utf-8") as archivo:
            json.dump(reporte_dict, archivo, indent=2, ensure_ascii=False)
        return True
    except OSError as error:
        print(f"Error al exportar el reporte JSON en '{ruta}': {error}")
        return False


def registrar_historial(ruta_historial, evento):
    """Agrega una linea con marca de tiempo a historial.txt en modo 'a'."""
    ruta = Path(ruta_historial)
    asegurar_directorio_datos(ruta.parent)
    marca_tiempo = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    linea = f"[{marca_tiempo}] {evento}\n"

    try:
        with open(ruta, mode="a", encoding="utf-8") as archivo:
            archivo.write(linea)
    except OSError as error:
        print(f"Aviso: no se pudo escribir en el historial '{ruta}': {error}")


def leer_historial(ruta_historial):
    """Lee el contenido de historial.txt; si no existe, avisa y retorna cadena vacia."""
    ruta = Path(ruta_historial)
    if not ruta.exists():
        print(f"Aviso: '{ruta}' aun no existe.")
        return ""

    try:
        with open(ruta, mode="r", encoding="utf-8") as archivo:
            return archivo.read()
    except OSError as error:
        print(f"Error al leer '{ruta}': {error}")
        return ""