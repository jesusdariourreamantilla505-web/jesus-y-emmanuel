Algoritmo EvaluarPrompt
	Definir textoPrompt, textoMinuscula Como Cadena
	Definir tieneInstruccion, tieneContexto, tieneEntrada, tieneSalida Como Logico
	Definir tieneClaridad, tieneEspecificidad, alertaResponsable Como Logico
	Definir tecnica, clasificacion Como Cadena
	Definir puntaje, numPalabras, penalizacionCorto, penalizacionAmbigua, descuentoAmbiguo Como Entero
	Definir pesoInstruccion, pesoContexto, pesoEntrada, pesoSalida Como Entero
	Definir pesoClaridad, pesoEspecificidad Como Entero
	Definir comillaDoble Como Caracter
	
	// Pesos definidos por Emanuel Portilla y Jesus Mantilla (suman 100)
	pesoInstruccion <- 25
	pesoContexto <- 15
	pesoEntrada <- 15
	pesoSalida <- 15
	pesoClaridad <- 15
	pesoEspecificidad <- 15
	
	// Inicializacion de variables
	textoMinuscula <- Minusculas(textoPrompt)
	numPalabras <- ContarPalabras(textoPrompt)
	puntaje <- 0
	tieneInstruccion <- Falso
	tieneContexto <- Falso
	tieneEntrada <- Falso
	tieneSalida <- Falso
	tieneClaridad <- Falso
	tieneEspecificidad <- Falso
	alertaResponsable <- Falso
	tecnica <- "zero-shot"
	clasificacion <- "Deficiente"
	
	Leer textoPrompt
	
	textoMinuscula <- Minusculas(textoPrompt)
	numPalabras <- ContarPalabras(textoPrompt)
	// 3. Evaluar Datos de entrada (etiquetas o datos concretos)
	Si ContieneTexto(textoMinuscula, "entrada:") O ContieneTexto(textoMinuscula, "codigo:") O ContieneTexto(textoMinuscula, "datos:") O ContieneTexto(textoMinuscula, "ejemplo:") Entonces
		tieneEntrada <- Verdadero
		puntaje <- puntaje + pesoEntrada
	FinSi
	
	// 1. Evaluar Instruccion (verbo de accion)
	Si ContieneTexto(textoMinuscula, "explica") O ContieneTexto(textoMinuscula, "escribe") O ContieneTexto(textoMinuscula, "genera") O ContieneTexto(textoMinuscula, "clasifica") O ContieneTexto(textoMinuscula, "revisa") O ContieneTexto(textoMinuscula, "resume") O ContieneTexto(textoMinuscula, "corrige") Entonces
		tieneInstruccion <- Verdadero
		puntaje <- puntaje + pesoInstruccion
	FinSi
	
	// 2. Evaluar Contexto (rol, situacion hipotetica o proposito)
	Si ContieneTexto(textoMinuscula, "actua como") O ContieneTexto(textoMinuscula, "eres") O ContieneTexto(textoMinuscula, "imagina") O ContieneTexto(textoMinuscula, "para") O ContieneTexto(textoMinuscula, "porque") O ContieneTexto(textoMinuscula, "situacion") Entonces
		tieneContexto <- Verdadero
		puntaje <- puntaje + pesoContexto
	FinSi
	
	// 3. Evaluar Datos de entrada (delimitadores o datos concretos)
	Si ContieneTexto(textoMinuscula, "```") O ContieneTexto(textoMinuscula, comillaDoble) O ContieneTexto(textoMinuscula, "entrada:") O ContieneTexto(textoMinuscula, "codigo:") O ContieneTexto(textoMinuscula, "datos:") Entonces
		tieneEntrada <- Verdadero
		puntaje <- puntaje + pesoEntrada
	FinSi
	
	// 4. Evaluar Indicador de salida (formato o limite)
	Si ContieneTexto(textoMinuscula, "tabla") O ContieneTexto(textoMinuscula, "json") O ContieneTexto(textoMinuscula, "lista") O ContieneTexto(textoMinuscula, "maximo") O ContieneTexto(textoMinuscula, "minimo") O ContieneTexto(textoMinuscula, "formato") Entonces
		tieneSalida <- Verdadero
		puntaje <- puntaje + pesoSalida
	FinSi
	
	// 5. Evaluar Claridad y division en tareas simples (sin exigir "paso 1" ni listas explicitas)
	Si numPalabras >= 5 Y numPalabras <= 120 Y No ContieneTexto(textoMinuscula, "y ademas") Y No ContieneTexto(textoMinuscula, "por otro lado") Entonces
		tieneClaridad <- Verdadero
		puntaje <- puntaje + pesoClaridad
	FinSi
	
	// 6. Evaluar Especificidad (detalles concretos o restricciones)
	Si ContieneTexto(textoMinuscula, "sin usar") O ContieneTexto(textoMinuscula, "evitando") O ContieneTexto(textoMinuscula, "incluye") O ContieneTexto(textoMinuscula, "solo") O ContieneTexto(textoMinuscula, "python") O ContieneTexto(textoMinuscula, "enfoque") Entonces
		tieneEspecificidad <- Verdadero
		puntaje <- puntaje + pesoEspecificidad
	FinSi
	
	// 7. Detectar tecnica de prompting
	Si ContieneTexto(textoMinuscula, "ejemplo 1") O ContieneTexto(textoMinuscula, "por ejemplo") O ContieneTexto(textoMinuscula, "caso 1") Entonces
		tecnica <- "few-shot"
	Sino
		Si ContieneTexto(textoMinuscula, "paso a paso") O ContieneTexto(textoMinuscula, "razonamiento") O ContieneTexto(textoMinuscula, "analiza antes") Entonces
			tecnica <- "chain-of-thought"
		Sino
			tecnica <- "zero-shot"
		FinSi
	FinSi
	
	// 8. Aplicar penalizaciones
	penalizacionCorto <- 0
	Si numPalabras < 6 Entonces
		penalizacionCorto <- 15
		puntaje <- puntaje - penalizacionCorto
	FinSi
	
	penalizacionAmbigua <- 0
	Si ContieneTexto(textoMinuscula, "algo") Entonces
		penalizacionAmbigua <- penalizacionAmbigua + 1
	FinSi
	Si ContieneTexto(textoMinuscula, "cosas") Entonces
		penalizacionAmbigua <- penalizacionAmbigua + 1
	FinSi
	Si ContieneTexto(textoMinuscula, "etc") Entonces
		penalizacionAmbigua <- penalizacionAmbigua + 1
	FinSi
	Si ContieneTexto(textoMinuscula, "como quieras") Entonces
		penalizacionAmbigua <- penalizacionAmbigua + 1
	FinSi
	
	descuentoAmbiguo <- penalizacionAmbigua * 5
	Si descuentoAmbiguo > 15 Entonces
		descuentoAmbiguo <- 15
	FinSi
	puntaje <- puntaje - descuentoAmbiguo
	
	// Limitar puntaje entre 0 y 100
	Si puntaje < 0 Entonces
		puntaje <- 0
	FinSi
	Si puntaje > 100 Entonces
		puntaje <- 100
	FinSi
	
	// 9. Clasificar segun puntaje
	Si puntaje >= 90 Entonces
		clasificacion <- "Excelente"
	Sino
		Si puntaje >= 70 Entonces
			clasificacion <- "Bueno"
		Sino
			Si puntaje >= 40 Entonces
				clasificacion <- "Regular"
			Sino
				clasificacion <- "Deficiente"
			FinSi
		FinSi
	FinSi
	
	// 10. Alerta de uso responsable (datos sensibles)
	Si ContieneTexto(textoMinuscula, "contrase") O ContieneTexto(textoMinuscula, "clave") O ContieneTexto(textoMinuscula, "tarjeta") O ContieneTexto(textoMinuscula, "cedula") O ContieneTexto(textoMinuscula, "correo personal") O ContieneTexto(textoMinuscula, "telefono") Entonces
		alertaResponsable <- Verdadero
	FinSi
	
	// 11. Mostrar resultados y sugerencias
	Escribir "----------------------------------------"
	Escribir "Puntaje final: ", puntaje, " / 100"
	Escribir "Clasificacion: ", clasificacion
	Escribir "Tecnica detectada: ", tecnica
	Escribir "Alerta uso responsable: ", alertaResponsable
	Escribir "----------------------------------------"
	
	Si No tieneInstruccion Entonces
		Escribir "Sugerencia: Agrega un verbo de accion claro (ej. explica, genera, revisa)."
	FinSi
	Si No tieneContexto Entonces
		Escribir "Sugerencia: Incluye un rol, situacion o proposito que oriente la respuesta."
	FinSi
	Si No tieneEntrada Entonces
		Escribir "Sugerencia: Agrega delimitadores o datos concretos con los que trabaje el modelo."
	FinSi
	Si No tieneSalida Entonces
		Escribir "Sugerencia: Indica el formato o limite esperado de salida (tabla, lista, JSON, etc.)."
	FinSi
	Si No tieneClaridad Entonces
		Escribir "Sugerencia: Redacta con mayor claridad y enfoca en una tarea principal sin saturar."
	FinSi
	Si No tieneEspecificidad Entonces
		Escribir "Sugerencia: Precisa restricciones o detalles concretos para evitar huecos interpretativos."
	FinSi
	Si penalizacionCorto > 0 Entonces
		Escribir "Sugerencia: Amplia el prompt; es demasiado corto."
	FinSi
	Si descuentoAmbiguo > 0 Entonces
		Escribir "Sugerencia: Evita palabras ambiguas como algo, cosas o etc."
	FinSi
	Si alertaResponsable Entonces
		Escribir "Alerta: Retira o reemplaza posibles datos sensibles del prompt."
	FinSi
FinAlgoritmo

// Devuelve Verdadero si buscarEn aparece dentro de textoBase
Funcion encontrado <- ContieneTexto(textoBase, buscarEn)
	Definir encontrado Como Logico
	Definir i, lenBase, lenBuscar Como Entero
	Definir fragmento Como Cadena
	
	encontrado <- Falso
	lenBase <- Longitud(textoBase)
	lenBuscar <- Longitud(buscarEn)
	
	Si lenBuscar > 0 Y lenBuscar <= lenBase Entonces
		Para i <- 1 Hasta (lenBase - lenBuscar + 1) Hacer
			fragmento <- Subcadena(textoBase, i, i + lenBuscar - 1)
			Si fragmento = buscarEn Entonces
				encontrado <- Verdadero
			FinSi
		FinPara
	FinSi
FinFuncion

// Funcion auxiliar para contar palabras separadas por espacios
Funcion total <- ContarPalabras(frase)
	Definir total, i, longitudTexto Como Entero
	Definir enPalabra Como Logico
	Definir caracterActual Como Caracter
	
	total <- 0
	enPalabra <- Falso
	longitudTexto <- Longitud(frase)
	
	Para i <- 1 Hasta longitudTexto Hacer
		caracterActual <- Subcadena(frase, i, i)
		Si caracterActual <> " " Entonces
			Si No enPalabra Entonces
				total <- total + 1
				enPalabra <- Verdadero
			FinSi
		Sino
			enPalabra <- Falso
		FinSi
	FinPara
FinFuncion