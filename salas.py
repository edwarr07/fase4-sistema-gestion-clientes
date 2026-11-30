
from datetime import datetime

from Clases.cliente import Cliente
from Clases.excepciones import (
    DatosInvalidosError,
    ServicioNoDisponibleError,
    ReservaNoValidaError
)

from Clases.logs import (
    registrar_evento,
    registrar_advertencia,
    registrar_error
)


class Salas:

    PAQUETES = [
        {"nombre": "Básico", "min": 1, "max": 15, "precio": 80000},
        {"nombre": "Pequeño", "min": 16, "max": 30, "precio": 90000},
        {"nombre": "Mediano", "min": 31, "max": 60, "precio": 105000},
        {"nombre": "Intermedio", "min": 61, "max": 100, "precio": 120000},
        {"nombre": "Grande", "min": 101, "max": 150, "precio": 140000},
        {"nombre": "Empresarial", "min": 151, "max": 200, "precio": 160000}
    ]

    def __init__(self):
        self.reservas = []
        registrar_evento("Módulo de salas inicializado")

    def obtener_paquete(self, personas):
        try:
            personas = int(personas)

            for paquete in self.PAQUETES:
                if paquete["min"] <= personas <= paquete["max"]:
                    return paquete

            return None

        except (ValueError, TypeError) as error:
            raise DatosInvalidosError(
                "La cantidad de personas debe ser un número entero"
            ) from error

    def calcular_precio(self, personas, horas):
        try:
            paquete = self.obtener_paquete(personas)

            if paquete is None:
                raise DatosInvalidosError(
                    "La capacidad debe estar entre 1 y 200 personas"
                )

            if isinstance(horas, bool) or not isinstance(horas, (int, float)):
                raise DatosInvalidosError(
                    "Las horas deben ser un número válido"
                )

            if horas <= 0:
                raise DatosInvalidosError(
                    "Las horas deben ser mayores que cero"
                )

            total = paquete["precio"] * horas

            registrar_evento(
                f"Precio de sala calculado: {total}"
            )

            return total

        except DatosInvalidosError as error:
            registrar_error(str(error))
            raise

    def registrar_reserva(
        self, cliente, personas, fecha, hora_inicio, hora_fin
    ):
        try:
            if not isinstance(cliente, Cliente) or not cliente.validar():
                raise DatosInvalidosError(
                    "Debe seleccionar un cliente válido"
                )

            try:
                personas = int(personas)
            except (ValueError, TypeError) as error:
                raise DatosInvalidosError(
                    "La cantidad de personas no es válida"
                ) from error

            paquete = self.obtener_paquete(personas)

            if paquete is None:
                raise DatosInvalidosError(
                    "La capacidad debe estar entre 1 y 200 personas"
                )

            try:
                inicio = datetime.strptime(
                    f"{fecha} {hora_inicio}",
                    "%d/%m/%Y %H:%M"
                )

                fin = datetime.strptime(
                    f"{fecha} {hora_fin}",
                    "%d/%m/%Y %H:%M"
                )

            except (ValueError, TypeError) as error:
                raise DatosInvalidosError(
                    "Verifique la fecha y las horas ingresadas"
                ) from error

            if inicio <= datetime.now():
                raise DatosInvalidosError(
                    "La reserva debe ser para una fecha futura"
                )

            if fin <= inicio:
                raise DatosInvalidosError(
                    "La hora final debe ser posterior a la inicial"
                )

            horas = (fin - inicio).total_seconds() / 3600

            if horas % 1 != 0:
                raise DatosInvalidosError(
                    "La reserva debe ser por horas completas"
                )

            horas = int(horas)

            # Comprobar que no exista otra reserva en ese horario.
            for reserva in self.reservas:

                if reserva["estado"] != "Confirmada":
                    continue

                if reserva["fecha"] != fecha:
                    continue

                inicio_existente = datetime.strptime(
                    f"{reserva['fecha']} {reserva['hora_inicio']}",
                    "%d/%m/%Y %H:%M"
                )

                fin_existente = datetime.strptime(
                    f"{reserva['fecha']} {reserva['hora_fin']}",
                    "%d/%m/%Y %H:%M"
                )

                if inicio < fin_existente and fin > inicio_existente:
                    raise ServicioNoDisponibleError(
                        "Ya existe una reserva en ese horario"
                    )

            numero = max(
                (r["numero"] for r in self.reservas),
                default=0
            ) + 1

            total = self.calcular_precio(personas, horas)

            reserva = {
                "numero": numero,
                "cliente": cliente.nombre,
                "documento": cliente.documento,
                "personas": personas,
                "paquete": paquete["nombre"],
                "precio_hora": paquete["precio"],
                "fecha": fecha,
                "hora_inicio": hora_inicio,
                "hora_fin": hora_fin,
                "horas": horas,
                "total": total,
                "pago": "Pagado",
                "estado": "Confirmada",
                "fecha_registro": datetime.now().strftime(
                    "%d/%m/%Y %H:%M"
                )
            }

            self.reservas.append(reserva)

            registrar_evento(
                f"Reserva de sala registrada: {numero} - "
                f"Cliente: {cliente.documento}"
            )

            return reserva

        except (
            DatosInvalidosError,
            ServicioNoDisponibleError
        ) as error:
            registrar_error(
                f"Error al registrar reserva de sala: {error}"
            )
            raise

    def cancelar_reserva(self, numero):
        try:
            reserva = self.buscar_reserva(numero)

            if reserva is None:
                raise ReservaNoValidaError(
                    "No se encontró la reserva"
                )

            if reserva["estado"] == "Cancelada":
                raise ReservaNoValidaError(
                    "Esta reserva ya está cancelada"
                )

            reserva["estado"] = "Cancelada"

            registrar_evento(
                f"Reserva de sala cancelada: {numero}"
            )

            return reserva

        except ReservaNoValidaError as error:
            registrar_error(str(error))
            raise

    def buscar_reserva(self, numero):
        try:
            numero = int(numero)

            return next(
                (
                    r for r in self.reservas
                    if r["numero"] == numero
                ),
                None
            )

        except (ValueError, TypeError) as error:
            raise DatosInvalidosError(
                "El número de reserva no es válido"
            ) from error
