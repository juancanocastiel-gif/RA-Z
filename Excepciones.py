class ErrorSistemaFJ(Exception):
    """Excepción base para todos los errores controlados de Software FJ."""
    pass


class DatoInvalidoError(ErrorSistemaFJ):
    """Se lanza cuando un parámetro tiene formato, tipo o valor incorrecto."""
    pass


class ServicioNoDisponibleError(ErrorSistemaFJ):
    """Se lanza cuando se intenta reservar un servicio inactivo o sin capacidad."""
    pass


class ReservaInvalidaError(ErrorSistemaFJ):
    """Se lanza ante conflictos de reserva, estados inválidos o parámetros faltantes."""
    pass


class CalculoInconsistenteError(ErrorSistemaFJ):
    """Se lanza si el resultado de tarifas, impuestos o descuentos es incoherente."""
    pass