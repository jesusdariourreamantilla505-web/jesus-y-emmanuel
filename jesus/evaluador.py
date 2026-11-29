RANGOS_CLASIFICACION = (
    ("Deficiente", 0, 39),
    ("Regular", 40, 69),
    ("Bueno", 70, 89),
    ("Excelente", 90, 100),
)

PESOS_POR_DEFECTO = {
    "instruccion": 25,
    "contexto": 15,
    "datos_entrada": 15,
    "indicador_salida": 15,
    "claridad": 15,
    "especificidad": 15,
}

# Unica variable global justificada del programa: cuenta evaluaciones realizadas en la sesion
evaluaciones_realizadas = 0


def _contiene_alguna_clave(texto_minuscula, palabras_clave):
    """Retorna True si algun termino o frase del conjunto aparece en el texto."""
    for clave in palabras_clave:
        if clave and clave.lower() in texto_minuscula:
            return True
    return False


def _contar_palabras(texto):
    """Cuenta palabras separadas por espacios sin depender de librerias externas."""
    return len(texto.split())


def clasificar_puntaje(puntaje, rangos=RANGOS_CLASIFICACION):
    """Clasifica un puntaje numerico usando la tupla de rangos fijos."""
    for etiqueta, minimo, maximo in rangos:
        if minimo <= puntaje <= maximo:
            return etiqueta
    return "Deficiente"


def detectar_tecnica(texto_minuscula, cfg_tecnicas):
    """Identifica si el prompt usa few-shot, chain-of-thought o zero-shot."""
    claves_few_shot = set(cfg_tecnicas.get("few-shot", ("ejemplo 1", "por ejemplo", "caso 1", "muestra")))
    claves_cot = set(
        cfg_tecnicas.get(
            "chain-of-thought",
            ("paso a paso", "razonamiento", "analiza antes", "explica como llegaste", "explica cómo llegaste"),
        )
    )

    if _contiene_alguna_clave(texto_minuscula, claves_few_shot):
        return "few-shot"
    if _contiene_alguna_clave(texto_minuscula, claves_cot):
        return "chain-of-thought"
    return "zero-shot"


def ajustar_pesos(*extras, **pesos_override):
    """Combina pesos por defecto con ajustes opcionales via *args y **kwargs."""
    pesos = dict(PESOS_POR_DEFECTO)

    for diccionario_extra in extras:
        if isinstance(diccionario_extra, dict):
            for clave, valor in diccionario_extra.items():
                if clave in pesos and isinstance(valor, (int, float)):
                    pesos[clave] = int(valor)

    for clave, valor in pesos_override.items():
        if clave in pesos and isinstance(valor, (int, float)):
            pesos[clave] = int(valor)

    return pesos


def evaluar_prompt(prompt_dict, criterios_cfg=None, incluir_sugerencias=True):
    """Evalua un prompt (0 a 100) y retorna elementos, tecnica, penalizaciones y alertas."""
    global evaluaciones_realizadas

    config = criterios_cfg if isinstance(criterios_cfg, dict) else {}
    criterios_detalle = config.get("criterios", {})
    penalizaciones_cfg = config.get("penalizaciones", {})
    tecnicas_cfg = config.get("tecnicas", {})
    responsable_cfg = config.get("uso_responsable", {})

    pesos = ajustar_pesos(config.get("pesos", {}))

    texto_original = str(prompt_dict.get("texto", ""))
    texto_minuscula = texto_original.lower()
    num_palabras = _contar_palabras(texto_original)

    # Conjuntos de palabras clave por criterio
    claves_instruccion = set(
        criterios_detalle.get("instruccion", {}).get(
            "palabras_clave",
            ("explica", "escribe", "genera", "clasifica", "revisa", "resume", "corrige", "crea", "analiza", "compara"),
        )
    )
    claves_contexto = set(
        criterios_detalle.get("contexto", {}).get(
            "palabras_clave",
            ("actua como", "actúa como", "eres", "imagina", "para", "porque", "situacion", "situación", "en el contexto de", "como mentor"),
        )
    )
    claves_entrada = set(
        criterios_detalle.get("datos_entrada", {}).get(
            "palabras_clave",
            ("```", '"', "'", "entrada:", "codigo:", "código:", "datos:", "ejemplo:", "texto:"),
        )
    )
    claves_salida = set(
        criterios_detalle.get("indicador_salida", {}).get(
            "palabras_clave",
            ("tabla", "json", "lista", "maximo", "máximo", "minimo", "mínimo", "formato", "pasos", "puntos", "lineas", "líneas"),
        )
    )
    claves_especificidad = set(
        criterios_detalle.get("especificidad", {}).get(
            "palabras_clave",
            ("sin usar", "evitando", "incluye", "solo", "python", "enfoque", "restriccion", "restricción", "exactamente", "version", "versión"),
        )
    )

    cfg_claridad = criterios_detalle.get("claridad", {})
    max_palabras_claridad = int(cfg_claridad.get("max_palabras", 120))
    conectores_saturacion = set(
        cfg_claridad.get(
            "conectores_saturacion",
            ("y ademas", "y además", "por otro lado", "ademas de eso", "además de eso"),
        )
    )

    puntaje = 0
    sugerencias = []

    tiene_instruccion = _contiene_alguna_clave(texto_minuscula, claves_instruccion)
    if tiene_instruccion:
        puntaje += pesos["instruccion"]
    elif incluir_sugerencias:
        sugerencias.append(
            criterios_detalle.get("instruccion", {}).get(
                "sugerencia",
                "Agrega un verbo de accion claro (ej. explica, genera, revisa).",
            )
        )

    tiene_contexto = _contiene_alguna_clave(texto_minuscula, claves_contexto)
    if tiene_contexto:
        puntaje += pesos["contexto"]
    elif incluir_sugerencias:
        sugerencias.append(
            criterios_detalle.get("contexto", {}).get(
                "sugerencia",
                "Incluye un rol, situacion o proposito que oriente la respuesta.",
            )
        )

    tiene_entrada = _contiene_alguna_clave(texto_minuscula, claves_entrada)
    if tiene_entrada:
        puntaje += pesos["datos_entrada"]
    elif incluir_sugerencias:
        sugerencias.append(
            criterios_detalle.get("datos_entrada", {}).get(
                "sugerencia",
                "Agrega delimitadores o datos concretos con los que trabaje el modelo.",
            )
        )

    tiene_salida = _contiene_alguna_clave(texto_minuscula, claves_salida)
    if tiene_salida:
        puntaje += pesos["indicador_salida"]
    elif incluir_sugerencias:
        sugerencias.append(
            criterios_detalle.get("indicador_salida", {}).get(
                "sugerencia",
                "Indica el formato o limite esperado para la respuesta.",
            )
        )

    # Claridad y division en tareas simples (sin exigir "paso 1" ni listas explicitas)
    sin_saturacion = not _contiene_alguna_clave(texto_minuscula, conectores_saturacion)
    tiene_claridad = (num_palabras >= 5) and (num_palabras <= max_palabras_claridad) and sin_saturacion
    if tiene_claridad:
        puntaje += pesos["claridad"]
    elif incluir_sugerencias:
        sugerencias.append(
            cfg_claridad.get(
                "sugerencia",
                "Redacta con claridad y enfoca en una tarea principal sin saturar ni encadenar muchas demandas.",
            )
        )

    tiene_especificidad = _contiene_alguna_clave(texto_minuscula, claves_especificidad)
    if tiene_especificidad:
        puntaje += pesos["especificidad"]
    elif incluir_sugerencias:
        sugerencias.append(
            criterios_detalle.get("especificidad", {}).get(
                "sugerencia",
                "Agrega restricciones o detalles concretos para evitar huecos interpretativos.",
            )
        )

    tecnica = detectar_tecnica(texto_minuscula, tecnicas_cfg)

    # Penalizaciones
    min_palabras = int(penalizaciones_cfg.get("min_palabras", 6))
    penalizacion_corto = int(penalizaciones_cfg.get("penalizacion_corto", 15))
    puntos_por_ambigua = int(penalizaciones_cfg.get("puntos_por_ambigua", 5))
    max_penalizacion_ambigua = int(penalizaciones_cfg.get("max_penalizacion_ambigua", 15))
    palabras_ambiguas = set(
        penalizaciones_cfg.get(
            "palabras_ambiguas",
            ("algo", "cosas", "etc", "como quieras", "bien hecho", "lo que sea"),
        )
    )

    penalizacion_aplicada = 0
    if num_palabras < min_palabras:
        puntaje -= penalizacion_corto
        penalizacion_aplicada += penalizacion_corto
        if incluir_sugerencias:
            sugerencias.append(
                penalizaciones_cfg.get(
                    "sugerencia_corto",
                    "Amplia el prompt; es demasiado corto para dar una indicacion precisa.",
                )
            )

    conteo_ambiguas = 0
    for palabra_ambigua in palabras_ambiguas:
        if palabra_ambigua and palabra_ambigua.lower() in texto_minuscula:
            conteo_ambiguas += 1

    if conteo_ambiguas > 0:
        descuento_ambiguo = conteo_ambiguas * puntos_por_ambigua
        if descuento_ambiguo > max_penalizacion_ambigua:
            descuento_ambiguo = max_penalizacion_ambigua
        puntaje -= descuento_ambiguo
        penalizacion_aplicada += descuento_ambiguo
        if incluir_sugerencias:
            sugerencias.append(
                penalizaciones_cfg.get(
                    "sugerencia_ambigua",
                    "Evita palabras ambiguas como 'algo', 'cosas' o 'etc.' y usa terminos concretos.",
                )
            )

    # Limitar puntaje final en el rango [0, 100]
    if puntaje < 0:
        puntaje = 0
    elif puntaje > 100:
        puntaje = 100

    clasificacion = clasificar_puntaje(puntaje)

    # Alerta de uso responsable (no resta puntos de calidad, pero marca alerta)
    claves_sensibles = set(
        responsable_cfg.get(
            "palabras_sensibles",
            ("contraseña", "contrasena", "clave", "tarjeta", "cvv", "cedula", "cédula", "correo personal", "telefono", "teléfono", "token", "api_key"),
        )
    )
    alerta_responsable = _contiene_alguna_clave(texto_minuscula, claves_sensibles)
    if alerta_responsable and incluir_sugerencias:
        sugerencias.append(
            responsable_cfg.get(
                "sugerencia",
                "Alerta de uso responsable: retira o anonimiza posibles datos sensibles.",
            )
        )

    evaluaciones_realizadas += 1

    elementos = {
        "instruccion": tiene_instruccion,
        "contexto": tiene_contexto,
        "datos_entrada": tiene_entrada,
        "indicador_salida": tiene_salida,
        "claridad": tiene_claridad,
        "especificidad": tiene_especificidad,
    }

    return {
        "id": prompt_dict.get("id", ""),
        "titulo": prompt_dict.get("titulo", ""),
        "tema": prompt_dict.get("tema", ""),
        "puntaje": puntaje,
        "clasificacion": clasificacion,
        "tecnica": tecnica,
        "penalizacion_total": penalizacion_aplicada,
        "alerta_responsable": alerta_responsable,
        "elementos": elementos,
        "sugerencias": sugerencias,
    }


def evaluar_todos(prompts, criterios_cfg=None, incluir_sugerencias=True):
    """Evalua una lista completa de prompts y retorna la lista de resultados."""
    resultados = []
    for prompt in prompts:
        resultados.append(
            evaluar_prompt(
                prompt,
                criterios_cfg=criterios_cfg,
                incluir_sugerencias=incluir_sugerencias,
            )
        )
    return resultados
