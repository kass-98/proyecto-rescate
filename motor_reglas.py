
# Unidad 3: Sistema Basado en Reglas (SBR) y Encadenamiento hacia Adelante (Forward Chaining)

def ejecutar_motor_inferencia(temperatura, nivel_humo, ruido_detectado, prob_supervivencia):
    """
    Evalúa hechos en memoria mediante reglas de producción IF - THEN
    aplicando encadenamiento hacia adelante (Forward Chaining).
    """
    # 1. Memoria de Trabajo (Hechos iniciales)
    hechos = {
        "temperatura": temperatura,
        "nivel_humo": nivel_humo,
        "ruido": ruido_detectado,
        "prob_viva": prob_supervivencia,
        "peligro_termico": False,
        "riesgo_asfixia": False,
        "accion_robot": "Mantener Posición",
        "prioridad_triaje": "Sin Evaluar"
    }
    
    traza_reglas = []  # Registro paso a paso de las reglas disparadas

    # 2. Base de Conocimientos (Reglas IF - THEN) + Encadenamiento hacia adelante

    # Nivel 1 de Inferencia: Evaluación de condiciones ambientales
    if hechos["temperatura"] > 50:
        hechos["peligro_termico"] = True
        traza_reglas.append("R1: IF Temp > 50°C THEN Peligro_Térmico = True")

    if hechos["nivel_humo"] == "Alto":
        hechos["riesgo_asfixia"] = True
        traza_reglas.append("R2: IF Humo == Alto THEN Riesgo_Asfixia = True")

    # Nivel 2 de Inferencia: Decisión táctica del agente (usa hechos deducidos en Nivel 1)
    if hechos["peligro_termico"] and hechos["riesgo_asfixia"]:
        hechos["accion_robot"] = "EVACUAR_INMEDIATO_Y_ACTIVAR_EXTINTOR"
        traza_reglas.append("R3: IF Peligro_Térmico AND Riesgo_Asfixia THEN Acción = EVACUAR_INMEDIATO")
    elif hechos["peligro_termico"] or hechos["riesgo_asfixia"]:
        hechos["accion_robot"] = "EXTRACCIÓN_RÁPIDA_CON_ESCUDO"
        traza_reglas.append("R4: IF Peligro_Térmico OR Riesgo_Asfixia THEN Acción = EXTRACCIÓN_RÁPIDA")
    else:
        hechos["accion_robot"] = "ESTABILIZAR_EN_SITIO"
        traza_reglas.append("R5: IF NOT Peligro_Térmico AND NOT Riesgo_Asfixia THEN Acción = ESTABILIZAR_EN_SITIO")

    # Nivel 3 de Inferencia: Sistema Experto de Triaje Médico Inicial (U4.6)
    if hechos["ruido"] and hechos["prob_viva"] >= 60 and (hechos["peligro_termico"] or hechos["riesgo_asfixia"]):
        hechos["prioridad_triaje"] = "🔴 ROJO (Crítico - Rescate Prioritario)"
        traza_reglas.append("R6: IF Ruido AND Prob >= 60% AND Peligro_Ambiental THEN Triaje = ROJO")
    elif hechos["ruido"] and hechos["prob_viva"] >= 40:
        hechos["prioridad_triaje"] = "🟡 AMARILLO (Urgente - Estable)"
        traza_reglas.append("R7: IF Ruido AND Prob >= 40% THEN Triaje = AMARILLO")
    else:
        hechos["prioridad_triaje"] = "⚫ NEGRO/GRIS (Sin Signos / Baja Probabilidad)"
        traza_reglas.append("R8: IF NOT Ruido OR Prob < 40% THEN Triaje = NEGRO/GRIS")

    return hechos, traza_reglas
