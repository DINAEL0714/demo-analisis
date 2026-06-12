# Demo — Análisis de consumo, merma y zonas calientes

Prueba de concepto en Streamlit para análisis de costos fijos, stock, consumo y merma a partir de archivos Excel.

## Ejecutar localmente

```bash
pip install -r requirements.txt
python generar_datos_ejemplo.py   # opcional: crea datos_ejemplo.xlsx
streamlit run app.py
```

Si no subes archivo, la app muestra datos sintéticos de demostración.

## Formato del Excel

Tres hojas:

| Hoja | Columnas |
|---|---|
| `movimientos` | fecha, hora, producto, consumo, merma |
| `stock` | producto, stock_actual, stock_minimo, costo_unitario |
| `costos_fijos` | concepto, monto_mensual |

## Desplegar gratis en Streamlit Community Cloud

1. Sube esta carpeta a un repo de GitHub.
2. Entra a https://share.streamlit.io, conecta el repo y elige `app.py`.
3. Copia el link público y pégalo en tu propuesta.
