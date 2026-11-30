
from datetime import datetime

from Clases.excepciones import DatosInvalidosError
from Clases.entidad import EntidadSistema
from Clases.logs import registrar_advertencia


class Cliente(EntidadSistema):

    def __init__(self, nombres, apellidos, documento, correo):
        self.__nombres = self.validar_nombre(nombres, "Los nombres")
        self.__apellidos = self.validar_nombre(apellidos, "Los apellidos")
        self.__documento = self.validar_documento(documento)
        self.__correo = self.validar_correo(correo)
        self.__fecha_registro = datetime.now()

    # VALIDACIÓN DE NOMBRES Y APELLIDOS
    @staticmethod
    def validar_nombre(valor, campo):
        if not isinstance(valor, str) or not valor.strip():
            registrar_advertencia(
                f"Intento de registrar cliente sin {campo.lower()}"
            )
            raise DatosInvalidosError(
                f"{campo} son obligatorios"
            )

        palabras = valor.strip().split()

        if not all(palabra.isalpha() for palabra in palabras):
            registrar_advertencia(
                f"Se ingresaron caracteres inválidos en {campo.lower()}"
            )
            raise DatosInvalidosError(
                f"{campo} solo deben contener letras"
            )

        return " ".join(palabras)

    # VALIDACIÓN DEL DOCUMENTO
    @staticmethod
    def validar_documento(documento):
        documento = str(documento).strip()

        if not documento or not documento.isdigit():
            registrar_advertencia(
                "Intento de registrar cliente con documento inválido"
            )
            raise DatosInvalidosError(
                "El documento debe contener solamente números"
            )

        return documento

    # VALIDACIÓN DEL CORREO
    @staticmethod
    def validar_correo(correo):
        if not isinstance(correo, str):
            registrar_advertencia(
                "Intento de registrar cliente con correo inválido"
            )
            raise DatosInvalidosError(
                "El correo no es válido"
            )

        correo = correo.strip()

        if "@" not in correo or "." not in correo.split("@")[-1]:
            registrar_advertencia(
                "Intento de registrar cliente con correo inválido"
            )
            raise DatosInvalidosError(
                "Ingrese un correo electrónico válido"
            )

        return correo

    # PROPIEDADES PARA CONSULTAR LOS DATOS
    @property
    def nombres(self):
        return self.__nombres

    @property
    def apellidos(self):
        return self.__apellidos

    @property
    def nombre(self):
        return self.__nombres

    @property
    def nombre_completo(self):
        return f"{self.__nombres} {self.__apellidos}"

    @property
    def documento(self):
        return self.__documento

    @property
    def correo(self):
        return self.__correo

    @property
    def fecha_registro(self):
        return self.__fecha_registro

    # PERMITIR ASIGNAR LA FECHA DE REGISTRO
    @fecha_registro.setter
    def fecha_registro(self, valor):
        if not isinstance(valor, datetime):
            registrar_advertencia(
                "Intento de asignar una fecha de registro inválida"
            )
            raise DatosInvalidosError(
                "La fecha de registro no es válida"
            )

        self.__fecha_registro = valor

    # MOSTRAR INFORMACIÓN DEL CLIENTE
    def mostrar_informacion(self):
        print("Nombres:", self.nombres)
        print("Apellidos:", self.apellidos)
        print("Documento:", self.documento)
        print("Correo:", self.correo)
        print("Fecha de registro:", self.fecha_registro)

    # VALIDACIÓN GENERAL
    def validar(self):
        return (
            bool(self.nombres)
            and bool(self.apellidos)
            and bool(self.documento)
            and bool(self.correo)
        )
