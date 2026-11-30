
import math
from datetime import datetime

from Clases.cliente import Cliente
from Clases.excepciones import (
    DatosInvalidosError,
    ReservaNoValidaError
)

from Clases.logs import (
    registrar_evento,
    registrar_advertencia,
    registrar_error
)


class Asesorias:

    SERVICIOS = {
        "Instalación de software": 25000,
        "Soporte técnico": 35000,
        "Mantenimiento de software": 40000,
        "Asesoría en programación": 45000,
        "Desarrollo de software": 60000,
        "Bases de datos": 50000,
        "Redes y conectividad": 45000,
        "Capacitación": 35000
    }

    def __init__(self):
        self.registros = []
        registrar_evento("Módulo de asesorías inicializado")

    def calcular_total(self, servicio, fecha, hora_inicio, hora_fin):

        try:
            if servicio not in self.SERVICIOS:
                raise DatosInvalidosError(
                    "Seleccione un servicio válido"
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
                    "Verifique la fecha y las horas"
                ) from error

            if inicio <= datetime.now():
                raise DatosInvalidosError(
                    "La asesoría debe ser para una fecha futura"
                )

            if fin <= inicio:
                raise DatosInvalidosError(
                    "La hora final debe ser posterior a la inicial"
                )

            minutos = (
                fin - inicio
            ).total_seconds() / 60

            horas = math.ceil(minutos / 60)

            precio_hora = self.SERVICIOS[servicio]
            total = precio_hora * horas

            registrar_evento(
                f"Costo de asesoría calculado: {servicio} - Total: {total}"
            )

            return horas, precio_hora, total

        except DatosInvalidosError as error:
            registrar_error(
                f"Error al calcular asesoría: {error}"
            )
            raise

    def registrar_asesoria(
        self, cliente, servicio, fecha,
        hora_inicio, hora_fin, descripcion=""
    ):

        try:
            if not isinstance(cliente, Cliente) or not cliente.validar():
                raise DatosInvalidosError(
                    "Debe seleccionar un cliente válido"
                )

            if not isinstance(descripcion, str):
                raise DatosInvalidosError(
                    "La descripción debe ser un texto válido"
                )

            horas, precio_hora, total = self.calcular_total(
                servicio,
                fecha,
                hora_inicio,
                hora_fin
            )

            numero = max(
                (a["numero"] for a in self.registros),
                default=0
            ) + 1

            asesoria = {
                "numero": numero,
                "cliente": cliente.nombre,
                "documento": cliente.documento,
                "servicio": servicio,
                "descripcion": descripcion.strip(),
                "fecha": fecha,
                "hora_inicio": hora_inicio,
                "hora_fin": hora_fin,
                "horas": horas,
                "precio_hora": precio_hora,
                "total": total,
                "pago": "Pagado",
                "estado": "Programada",
                "fecha_registro": datetime.now().strftime(
                    "%d/%m/%Y %H:%M"
                )
            }

            self.registros.append(asesoria)

            registrar_evento(
                f"Asesoría registrada: {numero} - "
                f"Cliente: {cliente.documento}"
            )

            return asesoria

        except DatosInvalidosError as error:
            registrar_error(
                f"Error al registrar asesoría: {error}"
            )
            raise

    def buscar_asesoria(self, numero):

        try:
            numero = int(numero)

            asesoria = next(
                (
                    a for a in self.registros
                    if a["numero"] == numero
                ),
                None
            )

            if asesoria is None:
                registrar_advertencia(
                    f"No se encontró la asesoría: {numero}"
                )
            else:
                registrar_evento(
                    f"Consulta de asesoría: {numero}"
                )

            return asesoria

        except (ValueError, TypeError) as error:
            raise DatosInvalidosError(
                "El número de asesoría no es válido"
            ) from error

    def cancelar_asesoria(self, numero):

        try:
            asesoria = self.buscar_asesoria(numero)

            if asesoria is None:
                raise ReservaNoValidaError(
                    "No se encontró la asesoría"
                )

            if asesoria["estado"] == "Cancelada":
                raise ReservaNoValidaError(
                    "Esta asesoría ya está cancelada"
                )

            asesoria["estado"] = "Cancelada"

            registrar_evento(
                f"Asesoría cancelada: {numero}"
            )

            return asesoria

        except ReservaNoValidaError as error:
            registrar_error(str(error))
            raise
