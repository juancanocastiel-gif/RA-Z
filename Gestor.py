from typing import List, Optional
from src.modelos import Cliente, Servicio, Reserva
from src.excepciones import ErrorSistemaFJ, DatoInvalidoError, ReservaInvalidaError
from src.logger_config import configurar_logger


class GestorSoftwareFJ:
    """Controlador central que administra clientes, servicios y reservas en memoria."""

    def __init__(self):
        self._clientes: List[Cliente] = []
        self._servicios: List[Servicio] = []
        self._reservas: List[Reserva] = []
        self.logger = configurar_logger()
        self.logger.info("Sistema Software FJ inicializado correctamente en modo memoria.")

    def registrar_cliente(self, cliente: Cliente) -> bool:
        try:
            if any(c.id == cliente.id or c.documento == cliente.documento for c in self._clientes):
                raise DatoInvalidoError(f"Ya existe un cliente con ID '{cliente.id}' o documento '{cliente.documento}'.")
            self._clientes.append(cliente)
        except ErrorSistemaFJ as e:
            self.logger.error(f"Error al registrar cliente: {e}")
            return False
        else:
            self.logger.info(f"Cliente registrado con éxito -> {cliente.obtener_resumen()}")
            return True
        finally:
            self.logger.debug(f"Total clientes en memoria: {len(self._clientes)}")

    def registrar_servicio(self, servicio: Servicio) -> bool:
        try:
            if any(s.id == servicio.id for s in self._servicios):
                raise DatoInvalidoError(f"Ya existe un servicio con ID '{servicio.id}'.")
            self._servicios.append(servicio)
        except ErrorSistemaFJ as e:
            self.logger.error(f"Error al registrar servicio: {e}")
            return False
        else:
            self.logger.info(f"Servicio agregado al catálogo -> {servicio.obtener_resumen()}")
            return True
        finally:
            self.logger.debug(f"Total servicios en catálogo: {len(self._servicios)}")

    def crear_y_confirmar_reserva(
        self,
        id_reserva: str,
        id_cliente: str,
        id_servicio: str,
        duracion: int,
        impuesto: float = 0.19,
        descuento: float = 0.0,
        cargo_extra: Optional[float] = None
    ) -> Optional[Reserva]:
        reserva = None
        try:
            cliente = next((c for c in self._clientes if c.id == id_cliente), None)
            if not cliente:
                raise ReservaInvalidaError(f"Cliente con ID '{id_cliente}' no encontrado.")

            servicio = next((s for s in self._servicios if s.id == id_servicio), None)
            if not servicio:
                raise ReservaInvalidaError(f"Servicio con ID '{id_servicio}' no encontrado.")

            reserva = Reserva(id_reserva, cliente, servicio, duracion)
            reserva.confirmar(impuesto=impuesto, descuento=descuento, cargo_extra=cargo_extra)
            self._reservas.append(reserva)

        except ErrorSistemaFJ as e:
            causa = f" | Causa raíz: {e.__cause__}" if e.__cause__ else ""
            self.logger.error(f"Fallo en operación de reserva [{id_reserva}]: {e}{causa}")
            return None
        else:
            self.logger.info(f"Reserva confirmada -> {reserva.obtener_resumen()}")
            return reserva
        finally:
            self.logger.debug(f"Auditoría de reservas ejecutada. Total activas/históricas: {len(self._reservas)}")

    def cancelar_reserva(self, id_reserva: str) -> bool:
        try:
            reserva = next((r for r in self._reservas if r.id == id_reserva), None)
            if not reserva:
                raise ReservaInvalidaError(f"No existe la reserva '{id_reserva}' para cancelar.")
            reserva.cancelar()
        except ErrorSistemaFJ as e:
            self.logger.warning(f"No se pudo cancelar reserva [{id_reserva}]: {e}")
            return False
        else:
            self.logger.info(f"Reserva [{id_reserva}] cancelada y servicio liberado.")
            return True

    def procesar_reserva(self, id_reserva: str) -> bool:
        try:
            reserva = next((r for r in self._reservas if r.id == id_reserva), None)
            if not reserva:
                raise ReservaInvalidaError(f"No existe la reserva '{id_reserva}' para procesar.")
            reserva.procesar()
        except ErrorSistemaFJ as e:
            self.logger.warning(f"No se pudo procesar reserva [{id_reserva}]: {e}")
            return False
        else:
            self.logger.info(f"Reserva [{id_reserva}] procesada y finalizada con éxito.")
            return True