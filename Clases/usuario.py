
from Clases.logs import registrar_evento, registrar_advertencia


class Usuario:

    def __init__(self):
        self.__usuario = "programación"
        self.__contraseña = "programación"

    def validar(self, usuario, contraseña):

        if usuario == self.__usuario and contraseña == self.__contraseña:
            registrar_evento("Inicio de sesión exitoso")
            return True

        registrar_advertencia("Intento de inicio de sesión fallido")
        return False
