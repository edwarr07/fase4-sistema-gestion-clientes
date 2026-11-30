
from Clases.cliente import Cliente
from Clases.excepciones import (
    ClienteDuplicadoError,
    DatosInvalidosError
)
from Clases.logs import (
    registrar_evento,
    registrar_advertencia,
    registrar_error
)


class Clientes:

    def __init__(self):
        self.lista_clientes = []

    def agregar_cliente(self, cliente):
        try:
            if not isinstance(cliente, Cliente):
                raise DatosInvalidosError(
                    "Debe proporcionar un cliente válido"
                )

            if not cliente.validar():
                raise DatosInvalidosError(
                    "Los datos del cliente no son válidos"
                )

            for registro in self.lista_clientes:
                if registro.documento == cliente.documento:
                    registrar_advertencia(
                        f"Intento de registrar cliente duplicado: "
                        f"{cliente.documento}"
                    )
                    raise ClienteDuplicadoError(
                        "El cliente ya se encuentra registrado"
                    )

            self.lista_clientes.append(cliente)

            registrar_evento(
                f"Cliente registrado: {cliente.nombre_completo} - "
                f"Documento: {cliente.documento}"
            )

            return "Cliente registrado correctamente"

        except (ClienteDuplicadoError, DatosInvalidosError) as error:
            registrar_error(str(error))
            raise

    def buscar_cliente(self, documento):
        try:
            if documento is None or not str(documento).strip():
                raise DatosInvalidosError(
                    "Debe ingresar un documento para buscar"
                )

            documento = str(documento).strip()

            for cliente in self.lista_clientes:
                if cliente.documento == documento:
                    registrar_evento(
                        f"Consulta de cliente: {documento}"
                    )
                    return cliente

            registrar_advertencia(
                f"No se encontró el cliente con documento: {documento}"
            )
            return None

        except DatosInvalidosError as error:
            registrar_error(str(error))
            raise

    def mostrar_clientes(self):
        if not self.lista_clientes:
            print("No hay clientes registrados.")
            return

        for cliente in self.lista_clientes:
            cliente.mostrar_informacion()
            print("-------------------")
