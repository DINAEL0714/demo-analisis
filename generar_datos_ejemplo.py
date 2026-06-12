"""Genera un Excel de ejemplo (datos_ejemplo.xlsx) con la estructura
que espera la app: movimientos, stock y costos_fijos."""

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)

PRODUCTOS = ["Pan baguette", "Croissant", "Torta chocolate", "Empanada", "Galletas"]
COSTO_UNIT = {"Pan baguette": 0.8, "Croissant": 1.2, "Torta chocolate": 6.5,
              "Empanada": 1.5, "Galletas": 0.5}

# Patrón de demanda: más fuerte viernes-domingo y en horas pico (8-10, 12-14, 17-19)
PESO_DIA = {0: 0.8, 1: 0.7, 2: 0.9, 3: 1.0, 4: 1.4, 5: 1.7, 6: 1.5}  # lun=0
PESO_HORA = {h: 0.4 for h in range(7, 21)}
for h in (8, 9, 12, 13, 17, 18):
    PESO_HORA[h] = 1.6

filas = []
fechas = pd.date_range("2026-04-13", "2026-06-07", freq="D")  # 8 semanas
for fecha in fechas:
    for hora in range(7, 21):
        for prod in PRODUCTOS:
            base = 6 * PESO_DIA[fecha.dayofweek] * PESO_HORA[hora]
            consumo = max(0, int(rng.poisson(base)))
            merma = int(rng.binomial(consumo, 0.06)) if consumo else 0
            if consumo or merma:
                filas.append({"fecha": fecha.date(), "hora": hora, "producto": prod,
                              "consumo": consumo, "merma": merma})

movimientos = pd.DataFrame(filas)

stock = pd.DataFrame({
    "producto": PRODUCTOS,
    "stock_actual": [120, 80, 15, 95, 200],
    "stock_minimo": [100, 60, 10, 70, 150],
    "costo_unitario": [COSTO_UNIT[p] for p in PRODUCTOS],
})

costos_fijos = pd.DataFrame({
    "concepto": ["Alquiler", "Salarios", "Energía", "Internet y software", "Seguros"],
    "monto_mensual": [1800, 4200, 650, 120, 230],
})

with pd.ExcelWriter("datos_ejemplo.xlsx") as w:
    movimientos.to_excel(w, sheet_name="movimientos", index=False)
    stock.to_excel(w, sheet_name="stock", index=False)
    costos_fijos.to_excel(w, sheet_name="costos_fijos", index=False)

print(f"datos_ejemplo.xlsx creado: {len(movimientos)} registros de movimientos")
