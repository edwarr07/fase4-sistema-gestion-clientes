
import math
from datetime import datetime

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


class Inventario:

    def __init__(self):
        self.articulos = [
            {"codigo": "EQ001", "nombre": "Videobeam", "categoria": "Audiovisual", "precio": 15000, "total": 5, "disponibles": 5},
            {"codigo": "EQ002", "nombre": "Pantalla de proyeccion", "categoria": "Audiovisual", "precio": 8000, "total": 5, "disponibles": 5},
            {"codigo": "EQ003", "nombre": "Portatil", "categoria": "Computacion", "precio": 12000, "total": 5, "disponibles": 5},
            {"codigo": "EQ004", "nombre": "Parlante amplificado", "categoria": "Sonido", "precio": 15000, "total": 5, "disponibles": 5},
            {"codigo": "EQ005", "nombre": "Microfono inalambrico", "categoria": "Sonido", "precio": 8000, "total": 5, "disponibles": 5},
            {"codigo": "EQ006", "nombre": "Consola de sonido", "categoria": "Sonido", "precio": 15000, "total": 5, "disponibles": 5},
            {"codigo": "EQ007", "nombre": "Camara web", "categoria": "Computacion", "precio": 5000, "total": 5, "disponibles": 5},
            {"codigo": "EQ008", "nombre": "Router Wi-Fi", "categoria": "Redes", "precio": 5000, "total": 5, "disponibles": 5},
            {"codigo": "EQ009", "nombre": "Extension electrica", "categoria": "Accesorios", "precio": 3000, "total": 5, "disponibles": 5},
            {"codigo": "EQ010", "nombre": "Kit de sonido basico", "categoria": "Sonido", "precio": 30000, "total": 5, "disponibles": 5}
        ]

        self.alquileres = []

        registrar_evento("Inventario inicializado correctamente")

    def buscar_articulo(self, busqueda):

        if not isinstance(busqueda, str) or not busqueda.strip():
            raise DatosInvalidosError(
                "Debe ingresar un codigo o nombre de articulo"
            )

        busqueda = busqueda.strip().lower()

        for articulo in self.articulos:
            if (
                busqueda == articulo["codigo"].lower()
                or busqueda in articulo["nombre"].lower()
            ):
                registrar_evento(
                    f"Articulo consultado: {articulo['nombre']}"
                )
                return articulo

        registrar_advertencia(
            f"No se encontro el articulo: {busqueda}"
        )

        return None

    def registrar_alquiler(self, documento, productos):

        try:
            if documento is None or not str(documento).strip():
                raise DatosInvalidosError(
                    "Debe indicar el documento del cliente"
                )

            if not isinstance(productos, list) or not productos:
                raise DatosInvalidosError(
                    "Debe seleccionar al menos un articulo"
                )

            # Primero se comprueba toda la disponibilidad.
            detalle = []

            for producto in productos:

                if not isinstance(producto, dict):
                    raise DatosInvalidosError(
                        "Los datos del producto no son validos"
                    )

                articulo = self.buscar_articulo(
                    producto.get("codigo")
                )

                if articulo is None:
                    raise DatosInvalidosError(
                        "No se encontro un articulo del alquiler"
                    )

                try:
                    cantidad = int(producto.get("cantidad"))
                except (ValueError, TypeError) as error:
                    raise DatosInvalidosError(
                        "La cantidad del articulo no es valida"
                    ) from error

                if cantidad <= 0:
                    raise DatosInvalidosError(
                        "La cantidad debe ser mayor que cero"
                    )

                if cantidad > articulo["disponibles"]:
                    raise ServicioNoDisponibleError(
                        "No hay suficientes unidades de "
                        + articulo["nombre"]
                    )

                detalle.append({
                    "articulo": articulo,
                    "codigo": articulo["codigo"],
                    "nombre": articulo["nombre"],
                    "cantidad": cantidad,
                    "precio_hora": articulo["precio"]
                })

            # Solo se descuentan unidades cuando todo es válido.
            productos_alquilados = []

            for producto in detalle:

                articulo = producto["articulo"]
                cantidad = producto["cantidad"]

                articulo["disponibles"] -= cantidad

                productos_alquilados.append({
                    "codigo": producto["codigo"],
                    "nombre": producto["nombre"],
                    "cantidad": cantidad,
                    "precio_hora": producto["precio_hora"]
                })

            numero = max(
                (alquiler["numero"] for alquiler in self.alquileres),
                default=0
            ) + 1

            alquiler = {
                "numero": numero,
                "documento_cliente": str(documento).strip(),
                "fecha_entrega": datetime.now().isoformat(),
                "fecha_devolucion": None,
                "productos": productos_alquilados,
                "estado": "Alquilado",
                "horas_cobradas": 0,
                "total_pagar": 0
            }

            self.alquileres.append(alquiler)

            registrar_evento(
                f"Alquiler registrado: numero {numero} - "
                f"Cliente: {documento}"
            )

            return alquiler

        except (DatosInvalidosError, ServicioNoDisponibleError) as error:
            registrar_error(
                f"Error al registrar alquiler: {error}"
            )
            raise

    def registrar_devolucion(self, numero, fecha_devolucion):

        try:
            alquiler = next(
                (
                    registro for registro in self.alquileres
                    if registro["numero"] == numero
                ),
                None
            )

            if alquiler is None:
                raise ReservaNoValidaError(
                    "No se encontro el alquiler"
                )

            if alquiler["estado"] == "Devuelto":
                raise ReservaNoValidaError(
                    "Este alquiler ya fue cobrado"
                )

            try:
                fecha_inicio = datetime.fromisoformat(
                    alquiler["fecha_entrega"]
                )

                fecha_fin = datetime.strptime(
                    fecha_devolucion,
                    "%d/%m/%Y %H:%M"
                )

            except (ValueError, TypeError) as error:
                raise DatosInvalidosError(
                    "Use el formato DD/MM/AAAA HH:MM"
                ) from error

            if fecha_fin < fecha_inicio:
                raise DatosInvalidosError(
                    "La devolucion no puede ser anterior a la entrega"
                )

            minutos = (
                fecha_fin - fecha_inicio
            ).total_seconds() / 60

            horas = max(1, math.ceil(minutos / 60))

            total = sum(
                producto["precio_hora"]
                * producto["cantidad"]
                * horas
                for producto in alquiler["productos"]
            )

            # Se comprueba el inventario antes de devolver unidades.
            for producto in alquiler["productos"]:

                articulo = next(
                    (
                        registro for registro in self.articulos
                        if registro["codigo"] == producto["codigo"]
                    ),
                    None
                )

                if articulo is None:
                    raise DatosInvalidosError(
                        "No se encontro un equipo para completar la devolucion"
                    )

            # Devolver los equipos al inventario.
            for producto in alquiler["productos"]:

                articulo = self.buscar_articulo(
                    producto["codigo"]
                )

                articulo["disponibles"] += producto["cantidad"]

            alquiler["fecha_devolucion"] = fecha_fin.isoformat()
            alquiler["horas_cobradas"] = horas
            alquiler["total_pagar"] = total
            alquiler["estado"] = "Devuelto"

            registrar_evento(
                f"Devolucion registrada: alquiler {numero} - "
                f"Total: {total}"
            )

            return alquiler

        except (ReservaNoValidaError, DatosInvalidosError) as error:
            registrar_error(
                f"Error al registrar devolucion: {error}"
            )
            raise
