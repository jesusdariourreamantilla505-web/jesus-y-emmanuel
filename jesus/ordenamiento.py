def _clave_desempate_id(valor_id):
    """Convierte el id a entero cuando es numerico para comparar ids menores primero."""
    texto_id = str(valor_id).strip()
    try:
        return (0, int(texto_id))
    except ValueError:
        return (1, texto_id.lower())


def _va_antes(item_a, item_b):
    """Retorna True si item_a debe ir antes que item_b en el ranking."""
    puntaje_a = item_a.get("puntaje", 0)
    puntaje_b = item_b.get("puntaje", 0)

    if puntaje_a != puntaje_b:
        return puntaje_a > puntaje_b

    return _clave_desempate_id(item_a.get("id", "")) < _clave_desempate_id(item_b.get("id", ""))


def ordenar_ranking(resultados_evaluacion):
    """Ordena los resultados con algoritmo propio de insercion y asigna posicion."""
    lista_ordenada = []

    for elemento in resultados_evaluacion:
        copia = dict(elemento)
        lista_ordenada.append(copia)

    # Algoritmo propio: ordenamiento por insercion (sin sort() ni sorted())
    for indice in range(1, len(lista_ordenada)):
        actual = lista_ordenada[indice]
        posicion = indice - 1

        while posicion >= 0 and _va_antes(actual, lista_ordenada[posicion]):
            lista_ordenada[posicion + 1] = lista_ordenada[posicion]
            posicion -= 1

        lista_ordenada[posicion + 1] = actual

    for indice, item in enumerate(lista_ordenada, start=1):
        item["posicion"] = indice

    return lista_ordenada