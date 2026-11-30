
from Clases.reserva import Reserva
from Clases.excepciones import (
    ReservaNoValidaError,
    DatosInvalidosError
)
from Clases.logs import (
    registrar_evento,
    registrar_advertencia,
    registrar_error
)


class Reservas:

    def __init__(self):
        self.lista_reservas = []

    def agregar_reserva(self, reserva):
        try:
            if not isinstance(reserva, Reserva):
                raise ReservaNoValidaError(
                    "Debe proporcionar una reserva válida"
                )

            if not reserva.validar():
                raise ReservaNoValidaError(
                    "La reserva no cumple las condiciones necesarias"
                )

            for registro in self.lista_reservas:
                if (
                    registro.cliente.documento == reserva.cliente.documento
                    and registro.servicio.nombre == reserva.servicio.nombre
                    and registro.fecha == reserva.fecha
                ):
                    registrar_advertencia(
                        "Intento de registrar una reserva duplicada"
                    )
                    raise ReservaNoValidaError(
                        "Esta reserva ya existe"
                    )

            self.lista_reservas.append(reserva)

            registrar_evento(
                f"Reserva agregada: {reserva.servicio.nombre}"
            )

            return "Reserva registrada correctamente"

        except ReservaNoValidaError as error:
            registrar_error(str(error))
            raise

    def buscar_reserva(self, documento):
        documento = str(documento).strip()

        resultados = [
            reserva for reserva in self.lista_reservas
            if reserva.cliente.documento == documento
        ]

        if resultados:
            registrar_evento(
                f"Consulta de reservas del documento: {documento}"
            )
            return resultados[0]

        registrar_advertencia(
            f"No se encontraron reservas para el documento: {documento}"
        )
        return None

    def buscar_todas(self, documento):
        documento = str(documento).strip()

        resultados = [
            reserva for reserva in self.lista_reservas
            if reserva.cliente.documento == documento
        ]

        registrar_evento(
            f"Consulta de todas las reservas del documento: {documento}"
        )

        return resultados

    def mostrar_reservas(self):
        for reserva in self.lista_reservas:
            reserva.mostrar_reserva()
            print("-------------------")

    def obtener_por_estado(self, estado):
        if not isinstance(estado, str) or not estado.strip():
            raise DatosInvalidosError(
                "Debe indicar un estado válido"
            )

        resultados = [
            reserva for reserva in self.lista_reservas
            if reserva.estado.lower() == estado.strip().lower()
        ]

        registrar_evento(
            f"Consulta de reservas por estado: {estado}"
        )

        return resultados

    def cancelar_reserva(self, reserva):
        if reserva not in self.lista_reservas:
            registrar_advertencia(
                "Intento de cancelar una reserva inexistente"
            )
            raise ReservaNoValidaError(
                "La reserva no se encuentra registrada"
            )

        try:
            resultado = reserva.cancelar()
            registrar_evento(
                "Cancelación realizada desde la lista de reservas"
            )
            return resultado

        except ReservaNoValidaError as error:
            registrar_error(str(error))
            raise

    def confirmar_reserva(self, reserva):
        if reserva not in self.lista_reservas:
            registrar_advertencia(
                "Intento de confirmar una reserva inexistente"
            )
            raise ReservaNoValidaError(
                "La reserva no se encuentra registrada"
            )

        try:
            resultado = reserva.confirmar()
            registrar_evento(
                "Confirmación realizada desde la lista de reservas"
            )
            return resultado

        except ReservaNoValidaError as error:
            registrar_error(str(error))
            raise
