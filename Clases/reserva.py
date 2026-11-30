
from datetime import datetime

from Clases.entidad import EntidadSistema
from Clases.cliente import Cliente
from Clases.servicio import Servicio

from Clases.excepciones import (
    ReservaNoValidaError,
    DatosInvalidosError
)

from Clases.logs import (
    registrar_evento,
    registrar_advertencia,
    registrar_error
)


class Reserva(EntidadSistema):

    def __init__(self, cliente, servicio, fecha, personas=1, duracion=1):

        try:
            if not isinstance(cliente, Cliente):
                raise ReservaNoValidaError(
                    "Debe seleccionar un cliente válido"
                )

            if not isinstance(servicio, Servicio):
                raise ReservaNoValidaError(
                    "Debe seleccionar un servicio válido"
                )

            if not isinstance(fecha, str):
                raise ReservaNoValidaError(
                    "La fecha debe tener el formato DD/MM/AAAA"
                )

            try:
                datetime.strptime(fecha, "%d/%m/%Y")
            except ValueError as error:
                raise ReservaNoValidaError(
                    "La fecha debe tener el formato DD/MM/AAAA"
                ) from error

            if not cliente.validar():
                raise ReservaNoValidaError(
                    "Los datos del cliente no son válidos"
                )

            if not servicio.validar():
                raise ReservaNoValidaError(
                    "El servicio no cumple las condiciones necesarias"
                )

            if (
                isinstance(personas, bool)
                or not isinstance(personas, int)
                or personas <= 0
            ):
                raise DatosInvalidosError(
                    "La cantidad de personas debe ser un entero mayor que cero"
                )

            if (
                isinstance(duracion, bool)
                or not isinstance(duracion, (int, float))
                or duracion <= 0
            ):
                raise DatosInvalidosError(
                    "La duración debe ser un número mayor que cero"
                )

            if hasattr(servicio, "capacidad"):
                if personas > servicio.capacidad:
                    raise ReservaNoValidaError(
                        "La cantidad de personas supera la capacidad del espacio"
                    )

            self.cliente = cliente
            self.servicio = servicio
            self.fecha = fecha
            self.personas = personas
            self.duracion = duracion
            self.estado = "Pendiente"
            self.fecha_registro = datetime.now()

            registrar_evento(
                f"Reserva creada para cliente: {cliente.documento} - "
                f"Servicio: {servicio.nombre}"
            )

        except (ReservaNoValidaError, DatosInvalidosError) as error:
            registrar_error(f"Error al crear reserva: {error}")
            raise

    def validar(self):
        return (
            isinstance(self.cliente, Cliente)
            and isinstance(self.servicio, Servicio)
            and self.cliente.validar()
            and self.servicio.validar()
            and self.personas > 0
            and self.duracion > 0
        )

    def calcular_total(self, impuesto=0, descuento=0):
        try:
            total = self.servicio.calcular_costo(
                self.duracion,
                impuesto,
                descuento
            )

        except DatosInvalidosError as error:
            registrar_error(
                f"Error al calcular reserva: {error}"
            )
            raise ReservaNoValidaError(
                "No fue posible calcular el valor de la reserva"
            ) from error

        else:
            registrar_evento(
                f"Costo de reserva calculado: {total:.2f}"
            )
            return total

    def confirmar(self):
        if self.estado != "Pendiente":
            registrar_advertencia(
                "Intento de confirmar una reserva que no está pendiente"
            )
            raise ReservaNoValidaError(
                "Solamente se pueden confirmar reservas pendientes"
            )

        self.estado = "Confirmada"

        registrar_evento(
            f"Reserva confirmada: {self.cliente.documento} - "
            f"{self.servicio.nombre}"
        )

        return "Reserva confirmada correctamente"

    def cancelar(self):
        if self.estado == "Cancelada":
            registrar_advertencia(
                "Intento de cancelar una reserva ya cancelada"
            )
            raise ReservaNoValidaError(
                "La reserva ya se encuentra cancelada"
            )

        self.estado = "Cancelada"

        registrar_evento(
            f"Reserva cancelada: {self.cliente.documento} - "
            f"{self.servicio.nombre}"
        )

        return "Reserva cancelada correctamente"

    def procesar(self):
        try:
            if self.estado != "Confirmada":
                registrar_advertencia(
                    "Intento de procesar una reserva que no está confirmada"
                )
                raise ReservaNoValidaError(
                    "Solamente se pueden procesar reservas confirmadas"
                )

            total = self.calcular_total()

        except (ReservaNoValidaError, DatosInvalidosError) as error:
            registrar_error(
                f"Error al procesar reserva: {error}"
            )
            raise

        else:
            registrar_evento(
                "Reserva procesada correctamente"
            )
            return total

        finally:
            registrar_evento(
                "Finalización del proceso de reserva"
            )

    def mostrar_reserva(self):
        print("Cliente:", self.cliente.nombre_completo)
        print("Servicio:", self.servicio.nombre)
        print("Fecha:", self.fecha)
        print("Duración:", self.duracion)
        print("Personas:", self.personas)
        print("Estado:", self.estado)
        print("Precio:", self.calcular_total())
