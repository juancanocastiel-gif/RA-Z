from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional
from src.excepciones import (
    DatoInvalidoError,
    ServicioNoDisponibleError,
    ReservaInvalidaError,
    CalculoInconsistenteError,
)


class EntidadSistema(ABC):
    """Clase abstracta base que representa cualquier entidad del sistema Software FJ."""

    def __init__(self, id_entidad: str):
        if not id_entidad or not isinstance(id_entidad, str) or not id_entidad.strip():
            raise DatoInvalidoError("El ID de la entidad no puede estar vacío.")
        self._id = id_entidad.strip()
        self._fecha_creacion = datetime.now()

    @property
    def id(self) -> str:
        return self._id

    @abstractmethod
    def validar(self) -> bool:
        """Valida la integridad de los atributos de la entidad."""
        pass

    @abstractmethod
    def obtener_resumen(self) -> str:
        """Devuelve una descripción legible de la entidad."""
        pass


class Cliente(EntidadSistema):
    """Representa un cliente con datos personales encapsulados y validados."""

    def __init__(self, id_cliente: str, nombre: str, documento: str, correo: str):
        super().__init__(id_cliente)
        # Uso de setters para aplicar validación desde la construcción
        self.nombre = nombre
        self.documento = documento
        self.correo = correo
        self.validar()

    @property
    def nombre(self) -> str:
        return self._nombre

    @nombre.setter
    def nombre(self, valor: str):
        if not valor or len(valor.strip()) < 3:
            raise DatoInvalidoError(f"Nombre inválido: '{valor}'. Debe tener al menos 3 caracteres.")
        self._nombre = valor.strip()

    @property
    def documento(self) -> str:
        return self._documento

    @documento.setter
    def documento(self, valor: str):
        if not valor or not valor.strip().isdigit() or len(valor.strip()) < 6:
            raise DatoInvalidoError(f"Documento inválido: '{valor}'. Debe ser numérico de mínimo 6 dígitos.")
        self._documento = valor.strip()

    @property
    def correo(self) -> str:
        return self._correo

    @correo.setter
    def correo(self, valor: str):
        if not valor or "@" not in valor or "." not in valor.split("@")[-1]:
            raise DatoInvalidoError(f"Correo electrónico inválido: '{valor}'.")
        self._correo = valor.strip().lower()

    def validar(self) -> bool:
        return bool(self._id and self._nombre and self._documento and self._correo)

    def obtener_resumen(self) -> str:
        return f"Cliente [{self._id}] - {self._nombre} (CC: {self._documento}, Email: {self._correo})"


class Servicio(EntidadSistema, ABC):
    """Clase abstracta para los servicios ofrecidos por Software FJ."""

    def __init__(self, id_servicio: str, nombre: str, tarifa_base: float, disponible: bool = True):
        super().__init__(id_servicio)
        if not nombre or not nombre.strip():
            raise DatoInvalidoError("El nombre del servicio es obligatorio.")
        if not isinstance(tarifa_base, (int, float)) or tarifa_base <= 0:
            raise DatoInvalidoError(f"La tarifa base debe ser mayor a cero. Recibido: {tarifa_base}")

        self._nombre = nombre.strip()
        self._tarifa_base = float(tarifa_base)
        self._disponible = bool(disponible)

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def tarifa_base(self) -> float:
        return self._tarifa_base

    @property
    def disponible(self) -> bool:
        return self._disponible

    @disponible.setter
    def disponible(self, estado: bool):
        self._disponible = bool(estado)

    @abstractmethod
    def calcular_costo_base(self, duracion: int) -> float:
        """Método polimórfico que cada subclase implementa según su lógica de cobro."""
        pass

    def calcular_costo_total(
        self,
        duracion: int,
        impuesto: float = 0.19,
        descuento: float = 0.0,
        cargo_adicional: Optional[float] = None
    ) -> float:
        """
        Método sobrecargado mediante parámetros opcionales para calcular costos con
        impuestos (IVA 19% por defecto), descuentos y cargos extra.
        """
        if not isinstance(duracion, int) or duracion <= 0:
            raise DatoInvalidoError(f"La duración debe ser un entero positivo. Recibido: {duracion}")
        if not (0 <= impuesto <= 1):
            raise CalculoInconsistenteError(f"Porcentaje de impuesto fuera de rango [0-1]: {impuesto}")
        if not (0 <= descuento < 1):
            raise CalculoInconsistenteError(f"Porcentaje de descuento inválido [0-0.99]: {descuento}")

        subtotal = self.calcular_costo_base(duracion)
        if cargo_adicional is not None:
            if cargo_adicional < 0:
                raise CalculoInconsistenteError("El cargo adicional no puede ser negativo.")
            subtotal += cargo_adicional

        valor_con_descuento = subtotal * (1 - descuento)
        total = valor_con_descuento * (1 + impuesto)

        if total <= 0:
            raise CalculoInconsistenteError("El cálculo final arrojó un valor menor o igual a cero.")

        return round(total, 2)

    def validar(self) -> bool:
        return self._tarifa_base > 0 and bool(self._nombre)


class ReservaSala(Servicio):
    """Servicio especializado para reserva de salas de reuniones o capacitación."""

    def __init__(self, id_servicio: str, nombre: str, tarifa_hora: float, capacidad: int, disponible: bool = True):
        super().__init__(id_servicio, nombre, tarifa_hora, disponible)
        if not isinstance(capacidad, int) or capacidad <= 0:
            raise DatoInvalidoError("La capacidad de la sala debe ser un entero positivo.")
        self._capacidad = capacidad

    def calcular_costo_base(self, duracion_horas: int) -> float:
        # Si supera 4 horas se aplica tarifa preferencial del 90% por bloque extendido
        costo = self._tarifa_base * duracion_horas
        return costo * 0.90 if duracion_horas > 4 else costo

    def obtener_resumen(self) -> str:
        estado = "Disponible" if self._disponible else "Ocupada"
        return f"Sala [{self._id}] '{self._nombre}' | Cap: {self._capacidad} pers. | ${self._tarifa_base:,.0f}/h ({estado})"


class AlquilerEquipo(Servicio):
    """Servicio especializado para alquiler de hardware, portátiles o proyectores."""

    def __init__(self, id_servicio: str, nombre: str, tarifa_dia: float, serial: str, disponible: bool = True):
        super().__init__(id_servicio, nombre, tarifa_dia, disponible)
        if not serial or len(serial.strip()) < 4:
            raise DatoInvalidoError("El número de serial del equipo es obligatorio (mínimo 4 caracteres).")
        self._serial = serial.strip().upper()

    def calcular_costo_base(self, duracion_dias: int) -> float:
        # Incluye un seguro obligatorio fijo de $15.000 por alquiler
        seguro_equipo = 15000.0
        return (self._tarifa_base * duracion_dias) + seguro_equipo

    def obtener_resumen(self) -> str:
        estado = "Disponible" if self._disponible else "Alquilado"
        return f"Equipo [{self._id}] '{self._nombre}' (SN: {self._serial}) | ${self._tarifa_base:,.0f}/día ({estado})"


class AsesoriaEspecializada(Servicio):
    """Servicio especializado para consultoría en ingeniería y soporte técnico."""

    def __init__(self, id_servicio: str, nombre: str, tarifa_sesion: float, especialidad: str, disponible: bool = True):
        super().__init__(id_servicio, nombre, tarifa_sesion, disponible)
        if not especialidad or not especialidad.strip():
            raise DatoInvalidoError("La especialidad de la asesoría no puede estar vacía.")
        self._especialidad = especialidad.strip()

    def calcular_costo_base(self, num_sesiones: int) -> float:
        return self._tarifa_base * num_sesiones

    def obtener_resumen(self) -> str:
        estado = "Disponible" if self._disponible else "No disponible"
        return f"Asesoría [{self._id}] '{self._nombre}' ({self._especialidad}) | ${self._tarifa_base:,.0f}/sesión ({estado})"


class Reserva(EntidadSistema):
    """Integra un Cliente, un Servicio, duración y ciclo de vida de la reserva."""

    ESTADOS_VALIDOS = ("PENDIENTE", "CONFIRMADA", "CANCELADA", "PROCESADA")

    def __init__(self, id_reserva: str, cliente: Cliente, servicio: Servicio, duracion: int):
        super().__init__(id_reserva)
        if not isinstance(cliente, Cliente):
            raise ReservaInvalidaError("Se requiere una instancia válida de Cliente.")
        if not isinstance(servicio, Servicio):
            raise ReservaInvalidaError("Se requiere una instancia válida de Servicio.")
        if not servicio.disponible:
            raise ServicioNoDisponibleError(f"El servicio '{servicio.nombre}' no está disponible actualmente.")
        if not isinstance(duracion, int) or duracion <= 0:
            raise ReservaInvalidaError(f"Duración de reserva inválida: {duracion}.")

        self._cliente = cliente
        self._servicio = servicio
        self._duracion = duracion
        self._estado = "PENDIENTE"
        self._costo_final = 0.0

    @property
    def estado(self) -> str:
        return self._estado

    @property
    def costo_final(self) -> float:
        return self._costo_final

    def confirmar(self, impuesto: float = 0.19, descuento: float = 0.0, cargo_extra: Optional[float] = None):
        """Calcula el costo total, bloquea el servicio y confirma la reserva."""
        if self._estado != "PENDIENTE":
            raise ReservaInvalidaError(f"No se puede confirmar una reserva en estado '{self._estado}'.")
        if not self._servicio.disponible:
            raise ServicioNoDisponibleError(f"El servicio '{self._servicio.nombre}' dejó de estar disponible.")

        try:
            self._costo_final = self._servicio.calcular_costo_total(
                duracion=self._duracion,
                impuesto=impuesto,
                descuento=descuento,
                cargo_adicional=cargo_extra
            )
        except Exception as exc:
            # Encadenamiento de excepciones solicitado en la guía
            raise ReservaInvalidaError(f"Fallo al calcular el costo de la reserva {self._id}.") from exc

        self._servicio.disponible = False
        self._estado = "CONFIRMADA"

    def cancelar(self):
        """Cancela la reserva y libera el servicio asociado."""
        if self._estado == "PROCESADA":
            raise ReservaInvalidaError("No es posible cancelar una reserva que ya fue procesada.")
        if self._estado == "CANCELADA":
            raise ReservaInvalidaError("La reserva ya se encuentra cancelada.")

        self._estado = "CANCELADA"
        self._servicio.disponible = True

    def procesar(self):
        """Finaliza la prestación del servicio y libera el recurso."""
        if self._estado != "CONFIRMADA":
            raise ReservaInvalidaError(
                f"Solo se pueden procesar reservas CONFIRMADAS. Estado actual: '{self._estado}'."
            )
        self._estado = "PROCESADA"
        self._servicio.disponible = True

    def validar(self) -> bool:
        return self._estado in self.ESTADOS_VALIDOS and self._duracion > 0

    def obtener_resumen(self) -> str:
        return (
            f"Reserva [{self._id}] | Estado: {self._estado} | Cliente: {self._cliente.nombre} | "
            f"Servicio: {self._servicio.nombre} | Duración: {self._duracion} | Total: ${self._costo_final:,.2f}"
        )