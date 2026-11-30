
from Clases.servicio import Servicio
from Clases.excepciones import DatosInvalidosError
from Clases.logs import (
    registrar_evento,
    registrar_advertencia,
    registrar_error
)


class Servicios:

    def __init__(self):
        self.lista_servicios = []

    def agregar_servicio(self, servicio):
        try:
            if not isinstance(servicio, Servicio):
                raise DatosInvalidosError(
                    "Debe proporcionar un servicio válido"
                )

            if not servicio.validar():
                raise DatosInvalidosError(
                    "El servicio no cumple las condiciones necesarias"
                )

            for registro in self.lista_servicios:
                if registro.nombre.lower() == servicio.nombre.lower():
                    registrar_advertencia(
                        f"Intento de registrar servicio duplicado: "
                        f"{servicio.nombre}"
                    )
                    raise DatosInvalidosError(
                        "El servicio ya se encuentra registrado"
                    )

            self.lista_servicios.append(servicio)

            registrar_evento(
                f"Servicio agregado al catálogo: {servicio.nombre}"
            )

            return "Servicio registrado correctamente"

        except DatosInvalidosError as error:
            registrar_error(str(error))
            raise

    def mostrar_servicios(self):
        if not self.lista_servicios:
            print("No hay servicios registrados.")
            return

        for servicio in self.lista_servicios:
            print(servicio.describir())
            print("-------------------")
