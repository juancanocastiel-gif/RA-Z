from src.modelos import Cliente, ReservaSala, AlquilerEquipo, AsesoriaEspecializada
from src.gestor import GestorSoftwareFJ
from src.excepciones import ErrorSistemaFJ


def ejecutar_simulacion():
    sistema = GestorSoftwareFJ()
    print("\n=== INICIO DE SIMULACIÓN OPERATIVA: SOFTWARE FJ ===\n")

    # 1. Registro válido de Cliente 1
    try:
        c1 = Cliente("CLI-01", "Juan Felipe Cano", "1065890123", "juan.cano@softwarefj.com")
        sistema.registrar_cliente(c1)
    except ErrorSistemaFJ as e:
        sistema.logger.error(f"Error instanciando CLI-01: {e}")

    # 2. Registro válido de Cliente 2
    try:
        c2 = Cliente("CLI-02", "Laura Mendoza", "1065443210", "laura.mendoza@correo.com")
        sistema.registrar_cliente(c2)
    except ErrorSistemaFJ as e:
        sistema.logger.error(f"Error instanciando CLI-02: {e}")

    # 3. Registro INVÁLIDO de Cliente (correo sin arroba y documento corto)
    try:
        c_invalido = Cliente("CLI-03", "Carlos", "123", "correo_invalido.com")
        sistema.registrar_cliente(c_invalido)
    except ErrorSistemaFJ as e:
        sistema.logger.error(f"[Operación 3 Controlada] Fallo esperado al crear cliente inválido: {e}")

    # 4. Registro válido de Servicio 1: Sala de Juntas
    try:
        s1 = ReservaSala("SRV-01", "Sala Innovación Norte", 80000, capacidad=12)
        sistema.registrar_servicio(s1)
    except ErrorSistemaFJ as e:
        sistema.logger.error(f"Error instanciando SRV-01: {e}")

    # 5. Registro válido de Servicio 2: Alquiler de Equipo
    try:
        s2 = AlquilerEquipo("SRV-02", "Workstation Dell Precision", 65000, serial="DL-998877")
        sistema.registrar_servicio(s2)
    except ErrorSistemaFJ as e:
        sistema.logger.error(f"Error instanciando SRV-02: {e}")

    # 6. Registro válido de Servicio 3: Asesoría Especializada
    try:
        s3 = AsesoriaEspecializada("SRV-03", "Auditoría Arquitectura Cloud", 150000, "Infraestructura TI")
        sistema.registrar_servicio(s3)
    except ErrorSistemaFJ as e:
        sistema.logger.error(f"Error instanciando SRV-03: {e}")

    # 7. Creación INVÁLIDA de Servicio (tarifa negativa)
    try:
        s_invalido = ReservaSala("SRV-04", "Sala Fantasma", -50000, capacidad=5)
        sistema.registrar_servicio(s_invalido)
    except ErrorSistemaFJ as e:
        sistema.logger.error(f"[Operación 7 Controlada] Fallo esperado al crear servicio inválido: {e}")

    # 8. Reserva EXITOSA 1 (Sala por 5 horas -> aplica tarifa extendida + IVA)
    sistema.crear_y_confirmar_reserva("RES-01", "CLI-01", "SRV-01", duracion=5)

    # 9. Reserva FALLIDA (Intento de reservar SRV-01 que ya está ocupado por RES-01)
    sistema.crear_y_confirmar_reserva("RES-02", "CLI-02", "SRV-01", duracion=2)

    # 10. Reserva EXITOSA 2 (Alquiler de equipo por 3 días con descuento del 10% y cargo extra de transporte)
    sistema.crear_y_confirmar_reserva(
        "RES-03", "CLI-02", "SRV-02", duracion=3, descuento=0.10, cargo_extra=20000
    )

    # 11. Reserva FALLIDA con encadenamiento de excepciones (descuento inconsistente del 150%)
    sistema.crear_y_confirmar_reserva("RES-04", "CLI-01", "SRV-03", duracion=2, descuento=1.5)

    # 12. Ciclo de vida: Procesar RES-01 (libera la sala) y permitir nueva reserva RES-05
    sistema.procesar_reserva("RES-01")
    sistema.crear_y_confirmar_reserva("RES-05", "CLI-02", "SRV-01", duracion=2)

    # 13. Cancelación de RES-05 e intento inválido de cancelar una reserva ya procesada (RES-01)
    sistema.cancelar_reserva("RES-05")
    sistema.cancelar_reserva("RES-01")

    print("\n=== SIMULACIÓN FINALIZADA SIN INTERRUPCIONES ===")
    print("Revisa el archivo 'logs/sistema_fj.log' para auditar todos los eventos y excepciones.")


if __name__ == "__main__":
    ejecutar_simulacion()