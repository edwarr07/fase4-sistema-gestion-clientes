
from abc import ABC, abstractmethod
from datetime import datetime
from Clases.excepciones import DatosInvalidosError
from Clases.logs import registrar_evento, registrar_error
from Clases.entidad import EntidadSistema


class Servicio(EntidadSistema):

    def __init__(self, nombre, descripcion, precio):
        try:
            if not nombre or not descripcion:
                raise DatosInvalidosError(
                    "El nombre y la descripción son obligatorios"
                )

            if (
                isinstance(precio, bool)
                or not isinstance(precio, (int, float))
                or precio < 0
            ):
                raise DatosInvalidosError(
                    "El precio debe ser un número positivo o cero"
                )

            self.nombre = nombre
            self.descripcion = descripcion
            self.precio = precio
            self.fecha_registro = datetime.now()

            registrar_evento(
                f"Servicio creado: {self.nombre}"
            )

        except DatosInvalidosError as error:
            registrar_error(str(error))
            raise

    @abstractmethod
    def calcular_costo(self, duracion=1, impuesto=0, descuento=0):
        pass

    @abstractmethod
    def describir(self):
        pass

    @abstractmethod
    def validar(self):
        pass

    def validar_costos(self, duracion, impuesto, descuento):
        if (
            isinstance(duracion, bool)
            or not isinstance(duracion, (int, float))
            or duracion <= 0
            or isinstance(impuesto, bool)
            or not isinstance(impuesto, (int, float))
            or impuesto < 0
            or isinstance(descuento, bool)
            or not isinstance(descuento, (int, float))
            or not 0 <= descuento <= 100
        ):
            raise DatosInvalidosError(
                "Los valores del cálculo no son válidos"
            )
    def calcular_total(self, duracion=1, impuesto=0, descuento=0):
        try:
            self.validar_costos(duracion, impuesto, descuento)

            subtotal = self.precio * duracion
            total = subtotal * (1 + impuesto / 100) * (
                1 - descuento / 100
            )

            registrar_evento(
                f"Costo calculado para {self.nombre}: {total:.2f}"
            )

            return total

        except DatosInvalidosError as error:
            registrar_error(
                f"Error al calcular costo de {self.nombre}: {error}"
            )
            raise


class ReservaEspacio(Servicio):

    def __init__(self, nombre, descripcion, precio, capacidad):
        if capacidad <= 0:
            raise DatosInvalidosError(
                "La capacidad debe ser mayor que cero"
            )

        super().__init__(nombre, descripcion, precio)
        self.capacidad = capacidad

    def calcular_costo(self, duracion=1, impuesto=0, descuento=0):
        return self.calcular_total(duracion, impuesto, descuento)

    def describir(self):
        return (
            f"Reserva de espacio: {self.nombre}. "
            f"{self.descripcion}. Capacidad: {self.capacidad} personas."
        )

    def validar(self):
        return self.capacidad > 0


class AlquilerEquipo(Servicio):

    def __init__(self, nombre, descripcion, precio, cantidad):
        if cantidad <= 0:
            raise DatosInvalidosError(
                "La cantidad disponible debe ser mayor que cero"
            )

        super().__init__(nombre, descripcion, precio)
        self.cantidad = cantidad

    def calcular_costo(self, duracion=1, impuesto=0, descuento=0):
        return self.calcular_total(duracion, impuesto, descuento)

    def describir(self):
        return (
            f"Alquiler de equipo: {self.nombre}. "
            f"{self.descripcion}. Cantidad disponible: {self.cantidad}."
        )

    def validar(self):
        return self.cantidad > 0


class AsesoriaEspecializada(Servicio):

    def __init__(self, nombre, descripcion, precio, especialidad):
        if not especialidad:
            raise DatosInvalidosError(
                "La especialidad es obligatoria"
            )

        super().__init__(nombre, descripcion, precio)
        self.especialidad = especialidad

    def calcular_costo(self, duracion=1, impuesto=0, descuento=0):
        return self.calcular_total(duracion, impuesto, descuento)

    def describir(self):
        return (
            f"Asesoría: {self.nombre}. "
            f"{self.descripcion}. Especialidad: {self.especialidad}."
        )

    def validar(self):
        return bool(self.especialidad)
