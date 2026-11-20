# Clase para representar a un cliente
class Cliente:

    # Constructor de la clase
    def __init__(self, nombre, documento, correo):
        self.nombre = nombre
        self.documento = documento
        self.correo = correo

 # Metodo para mostrar la informacion del cliente
    def mostrar_informacion(self):
        print("Nombre:", self.nombre)
        print("Documento:", self.documento)
        print("Correo:", self.correo)


# Crear un cliente de prueba
cliente1 = Cliente("Carlos Perez", "123456789", "carlos@gmail.com")

# Mostrar la informacion del cliente
cliente1.mostrar_informacion()
