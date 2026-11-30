
from Clases.clientes import Clientes
from almacenamiento import cargar_datos
from interfaz import iniciar_interfaz


# Crear la lista de clientes
clientes = Clientes()

# Recuperar los clientes guardados
cargar_datos(clientes)

# Iniciar el programa
iniciar_interfaz(clientes)
