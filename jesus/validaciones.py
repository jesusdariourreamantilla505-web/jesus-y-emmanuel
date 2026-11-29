def leer_entero_en_rango(mensaje, minimo, maximo):
    """Solicita un entero dentro de [minimo, maximo] y maneja entradas invalidas."""
    while True:
        entrada = input(mensaje).strip()
        try:
            valor = int(entrada)
        except ValueError:
            print("Entrada invalida: debes escribir un numero entero.")
        else:
            if minimo <= valor <= maximo:
                return valor
            print(f"Opcion fuera de rango: elige un numero entre {minimo} y {maximo}.")


def leer_texto_no_vacio(mensaje):
    """Solicita un texto y evita que quede vacio o solo con espacios."""
    while True:
        texto = input(mensaje).strip()
        if texto:
            return texto
        print("Este campo no puede estar vacio. Intenta de nuevo.")


def es_id_repetido(nuevo_id, prompts):
    """Verifica si ya existe un prompt con el mismo id (comparacion sin mayusculas/espacios)."""
    id_normalizado = str(nuevo_id).strip().lower()
    for prompt in prompts:
        if str(prompt.get("id", "")).strip().lower() == id_normalizado:
            return True
    return False


def leer_id_unico(mensaje, prompts):
    """Pide un id de prompt no vacio y que no exista ya en la lista de prompts."""
    while True:
        nuevo_id = leer_texto_no_vacio(mensaje)
        if es_id_repetido(nuevo_id, prompts):
            print(f"El id '{nuevo_id}' ya existe. Ingresa un id diferente.")
        else:
            return nuevo_id


def confirmar_accion(mensaje):
    """Pide confirmacion de si/no y retorna True o False."""
    while True:
        respuesta = input(f"{mensaje} (s/n): ").strip().lower()
        if respuesta in ("s", "si", "sí"):
            return True
        if respuesta in ("n", "no"):
            return False
        print("Responde con 's' para si o 'n' para no.")