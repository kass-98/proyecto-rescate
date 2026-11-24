# Módulo de Representación del Conocimiento y Razonamiento - Unidad 2

def calcular_probabilidad_sobreviviente(temperatura, ruido_detectado):
    """
    Calcula P(Víctima Viva | Sensores) aplicando el Teorema de Bayes de forma secuencial.
    Demuestra Lógica No-Monótona (U2.7): nueva evidencia actualiza o revierte la creencia.
    """
    # 1. Probabilidad A Priori (Base)
    prob_viva = 0.50  

    # 2. Evidencia 1: Sensor Acústico (Ruido)
    if ruido_detectado:
        p_ruido_viva = 0.85     # P(Ruido | Viva)
        p_ruido_no_viva = 0.10  # P(Ruido | No Viva)
    else:
        p_ruido_viva = 0.15     # P(Silencio | Viva)
        p_ruido_no_viva = 0.90  # P(Silencio | No Viva)

    # Actualización Bayesiana 1: P(Viva | Ruido)
    num_1 = p_ruido_viva * prob_viva
    den_1 = num_1 + (p_ruido_no_viva * (1 - prob_viva))
    prob_tras_ruido = num_1 / den_1

    # 3. Evidencia 2: Sensor Térmico (Lógica No-Monótona)
    # La probabilidad posterior anterior se convierte en la nueva probabilidad a priori
    if temperatura > 50:
        p_temp_viva = 0.15      # Muy baja probabilidad de sobrevivir a >50°C
        p_temp_no_viva = 0.85   # Alta probabilidad de ambiente letal
    elif temperatura > 35:
        p_temp_viva = 0.45      # Estrés térmico moderado
        p_temp_no_viva = 0.55
    else:
        p_temp_viva = 0.80      # Temperatura favorable para la vida
        p_temp_no_viva = 0.20

    # Actualización Bayesiana 2: P(Viva | Ruido, Temperatura)
    num_2 = p_temp_viva * prob_tras_ruido
    den_2 = num_2 + (p_temp_no_viva * (1 - prob_tras_ruido))
    prob_final = num_2 / den_2

    return round(prob_tras_ruido * 100, 1), round(prob_final * 100, 1)


def generar_red_semantica(temperatura, nivel_humo, ruido_detectado):
    """
    Construye la Red Semántica del dominio de emergencia (U2.3, U2.4).
    Relaciona: Edificio -> Riesgo -> Nivel de Humo -> Estatus de Víctima.
    """
    # Inferencia de nodos según lecturas del entorno
    if temperatura > 50 or nivel_humo == "Alto":
        riesgo_edificio = "Riesgo Crítico (Colapso/Incendio)"
    elif temperatura > 35 or nivel_humo == "Medio":
        riesgo_edificio = "Riesgo Moderado (Inestable)"
    else:
        riesgo_edificio = "Riesgo Bajo (Controlado)"

    if nivel_humo == "Alto":
        impacto_humo = "Asfixia Inminente"
    elif nivel_humo == "Medio":
        impacto_humo = "Visibilidad Reducida"
    else:
        impacto_humo = "Aire Respirable"

    if ruido_detectado and temperatura <= 50:
        estatus_victima = "Consciente / Pidiendo Auxilio"
    elif not ruido_detectado and (temperatura > 50 or nivel_humo == "Alto"):
        estatus_victima = "Posible Inconsciencia / Estado Crítico"
    else:
        estatus_victima = "Requiere Inspección Visual"

    # Estructura de grafo semántico (Nodos y Relaciones dirigidas)
    relaciones = [
        {"origen": "Edificio (Zona Objetivo)", "relacion": "presenta", "destino": riesgo_edificio},
        {"origen": riesgo_edificio, "relacion": "genera", "destino": f"Humo {nivel_humo} ({impacto_humo})"},
        {"origen": f"Humo {nivel_humo} ({impacto_humo})", "relacion": "condiciona", "destino": estatus_victima},
        {"origen": "Sensor Térmico", "relacion": "registra", "destino": f"{temperatura} °C"},
        {"origen": "Sensor Acústico", "relacion": "detecta", "destino": "Golpes/Voces" if ruido_detectado else "Silencio"}
    ]

    return relaciones
