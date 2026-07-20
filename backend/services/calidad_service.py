"""
backend/services/calidad_service.py
Motor de Cálculos Automáticos para Registros de Calidad e Inocuidad (RC.CC.01 a RC.CC.17)
"""

def evaluar_humedad_recepcion(humedad_pct: float) -> dict:
    """RC.CC.01: Evaluación de Humedad en Recepción MP (Límite <= 23.0%)"""
    cumple = humedad_pct <= 23.0
    return {
        "humedad_registrada_pct": humedad_pct,
        "limite_maximo_pct": 23.0,
        "dictamen": "CONFORME TRANSPORTE" if cumple else "OBSERVADO HUMEDAD ALTA"
    }

def evaluar_control_ombligo(ombligo_pct: float) -> dict:
    """RC.CC: Evaluation of Ombligo % (Limit < 2.0%)"""
    cumple = ombligo_pct < 2.0
    return {
        "ombligo_pct": ombligo_pct,
        "limite_maximo_pct": 2.0,
        "cumplimiento": "DENTRO DE LÍMITES FSSC 22000" if cumple else "FUERA DE PARÁMETRO"
    }

def evaluar_caida_lonas(lona1_pct: float, lona2_pct: float) -> dict:
    """RC.CC.06: Control Caída de Lonas (Límite < 3.0%)"""
    cumple = (lona1_pct < 3.0) and (lona2_pct < 3.0)
    return {
        "lona_1_pct": lona1_pct,
        "lona_2_pct": lona2_pct,
        "limite_maximo_pct": 3.0,
        "dictamen": "CONFORME LONA 1 Y 2" if cumple else "OBSERVADO CAÍDA"
    }

def evaluar_defectos_cualitativos(danadas_pct: float, severas_pct: float, broken_a_pct: float) -> dict:
    """RC.CC.05: Control de Dañadas (<5%), Severas (<4%) y Broken A (<1%)"""
    cumple_danadas = danadas_pct < 5.0
    cumple_severas = severas_pct < 4.0
    cumple_broken = broken_a_pct < 1.0
    
    estado_global = cumple_danadas and cumple_severas and cumple_broken
    return {
        "danadas_pct": danadas_pct,
        "severas_pct": severas_pct,
        "broken_a_pct": broken_a_pct,
        "dictamen_fssc22000": "DENTRO DE ESTÁNDARES DE LA EMPRESA" if estado_global else "DESVIACIÓN CUALITATIVA"
    }
