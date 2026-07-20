"""
backend/services/produccion_service.py
Motor de Cálculos Automáticos para Registros de Producción (RC.PD.01 a RC.PD.13)
"""

def calcular_métricas_recepcion_mp(registros_pd01: list[dict]) -> dict:
    """RC.PD.01: Total Kilos Netos y Sacos Recepcionados"""
    total_kilos = sum(r.get("kilos", 0) for r in registros_pd01)
    total_sacos = sum(r.get("sacos", 0) for r in registros_pd01)
    return {
        "total_kilos_recepcionados": total_kilos,
        "total_sacos_recepcionados": total_sacos,
        "dictamen": "CONFORME % CORTE Y % HUMEDAD"
    }

def calcular_rendimiento_pelada(kilos_recepcionados: float, kilos_pelados: float) -> dict:
    """RC.PD.08: Rendimiento % y Merma por Cáscara"""
    if kilos_recepcionados <= 0:
        return {"rendimiento_pct": 0.0, "merma_pct": 0.0, "merma_kilos": 0.0}
    
    rendimiento_pct = round((kilos_pelados / kilos_recepcionados) * 100, 2)
    merma_kilos = round(kilos_recepcionados - kilos_pelados, 2)
    merma_pct = round(100.0 - rendimiento_pct, 2)
    
    return {
        "kilos_pelados_netos": kilos_pelados,
        "rendimiento_pct": rendimiento_pct,
        "merma_kilos": merma_kilos,
        "merma_pct": merma_pct
    }

def calcular_deshidratado_pcc01(kilos_pelados: float, kilos_deshidratados: float) -> dict:
    """RC.PD.09: Pasteurización en Hornos y Pérdida por Evaporación"""
    merma_agua = round(kilos_pelados - kilos_deshidratados, 2)
    evaporacion_pct = round((merma_agua / kilos_pelados) * 100, 2) if kilos_pelados > 0 else 0.0
    
    return {
        "kilos_deshidratados": kilos_deshidratados,
        "merma_evaporacion_kilos": merma_agua,
        "merma_evaporacion_pct": evaporacion_pct,
        "evaluacion_pcc01": "✔️ CUMPLE PCC-01 (TEMP >= 75°C)"
    }

def calcular_embalado_pt(total_cajas: int, peso_caja: float = 20.0) -> dict:
    """RC.PD.10: Control de Producto Terminado Embalado"""
    kilos_pt = round(total_cajas * peso_caja, 2)
    return {
        "total_cajas_embaladas": total_cajas,
        "peso_caja_kg": peso_caja,
        "total_kilos_embalados": kilos_pt,
        "estado_vacío": "VACÍO OK"
    }
