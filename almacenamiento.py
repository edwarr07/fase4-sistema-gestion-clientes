
from Clases.logs import registrar_evento


def guardar_datos(clientes):
    """
    Los clientes se mantienen en memoria mediante una lista.
    Este método se conserva temporalmente por compatibilidad
    con la interfaz mientras se realiza la integración.
    """
    registrar_evento(
        f"Clientes actualmente en memoria: "
        f"{len(clientes.lista_clientes)}"
    )


def cargar_datos(clientes):
    """
    El sistema inicia sin clientes registrados.
    Los clientes se administran mediante objetos y listas.
    """
    registrar_evento(
        "Sistema iniciado sin cargar archivos de datos"
    )
