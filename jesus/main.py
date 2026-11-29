from pathlib import Path
import archivos
import menu
import validaciones

BASE_DIR = Path(__file__).resolve().parent
DATOS_DIR = BASE_DIR / "datos"

RUTA_PROMPTS = DATOS_DIR / "prompts.csv"
RUTA_CRITERIOS = DATOS_DIR / "criterios.json"
RUTA_REPORTE = DATOS_DIR / "reporte_prompts.json"
RUTA_HISTORIAL = DATOS_DIR / "historial.txt"


def iniciar_aplicacion(
    ruta_prompts=RUTA_PROMPTS,
    ruta_criterios=RUTA_CRITERIOS,
    ruta_reporte=RUTA_REPORTE,
    ruta_historial=RUTA_HISTORIAL,
):
    """Inicializa carpetas, carga datos base y ejecuta el ciclo principal del menu."""
    archivos.asegurar_directorio_datos(DATOS_DIR)
    archivos.registrar_historial(ruta_historial, "Inicio de PromptCheck")

    criterios = archivos.cargar_criterios(ruta_criterios)
    prompts = archivos.cargar_prompts_csv(ruta_prompts)

    try:
        menu.ejecutar_menu(
            prompts=prompts,
            criterios=criterios,
            ruta_prompts=ruta_prompts,
            ruta_reporte=ruta_reporte,
            ruta_historial=ruta_historial,
        )
    except KeyboardInterrupt:
        print("\nPrograma interrumpido por el usuario.")
        archivos.registrar_historial(ruta_historial, "Salida por interrupcion de teclado")
    except Exception as error:
        print(f"\nError inesperado en el programa: {error}")
        archivos.registrar_historial(ruta_historial, f"Error inesperado: {error}")
    finally:
        archivos.registrar_historial(ruta_historial, "Fin de ejecucion de PromptCheck")


if __name__ == "__main__":
    iniciar_aplicacion()