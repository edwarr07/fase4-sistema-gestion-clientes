
class ErrorSistema(Exception):
    """Excepción base del sistema Software FJ."""
    pass


class DatosInvalidosError(ErrorSistema):
    """Se presenta cuando los datos ingresados no son válidos."""
    pass


class ServicioNoDisponibleError(ErrorSistema):
    """Se presenta cuando un servicio no está disponible."""
    pass


class ReservaNoValidaError(ErrorSistema):
    """Se presenta cuando una reserva no cumple las condiciones."""
    pass


class ClienteDuplicadoError(ErrorSistema):
    """Se presenta cuando el cliente ya está registrado."""
    pass
