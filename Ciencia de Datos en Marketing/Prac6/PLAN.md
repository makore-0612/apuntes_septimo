# PLAN — Zonas de batalla (U5 · Lab 2 · Equipo A)

**Objetivo:** entregar una visualización ejecutiva en un único archivo HTML que responda a la pregunta *¿en qué territorios competimos cuerpo a cuerpo con la competencia?*
**Tiempo disponible:** ~60 min.

---

## 1. Decisión: HTML estático (no Streamlit)

| | HTML estático | Streamlit |
|---|---|---|
| Entrega | 1 archivo, se abre con doble clic | Requiere `streamlit run` + Python instalado en quien lo revisa |
| Mapa con 9.6k puntos | Leaflet (canvas) lo maneja bien | `st.map`/pydeck también, pero más lento de iterar |
| Riesgo con 1 h | Bajo: el cálculo se hace una vez en Python | Medio: depurar la app y el layout |

**Elegido: HTML.** La parte geoespacial se calcula en Python con un script desechable (`analisis.py`) y los resultados se **incrustan como JSON** dentro del HTML. El evaluador no ve código, solo el tablero.

> Streamlit queda como plan B solo si algo del HTML se complica. El script de análisis sirve igual para ambos.

---

## 2. Arquitectura

```
coordenadas_tiendas.csv ─┐
                         ├─► analisis.py (geopandas) ─► datos embebidos ─► zonas_batalla.html
coordenadas_competencia.csv ┘                                              (Leaflet + HTML/CSS)
```

- **Requisito previo:** `pip install geopandas` (trae shapely y pyproj; hoy no están instalados).
- **Salida final:** `zonas_batalla.html`, autocontenido (solo las teselas del mapa base y Leaflet vienen de internet).
- `viz_zonas.html` se queda como referencia de estilo (paleta, tipografía, layout panel + mapa); no se modifica.

---

## 3. Análisis (`analisis.py`) — ~20 min

### 3.1 Carga y limpieza
- Leer con `encoding='utf-8-sig'` y `df.columns.str.strip()` (BOM y la columna `"Volumen "`).
- **Descartar** y registrar cuántos registros se eliminan (dato para una nota al pie del tablero):
  - Propias: 5 sin coordenadas, 1 con `Longitud = 0`, 1 con `Latitud = 28841225`.
  - Competencia: ~140 fuera de México (lat > 32.7, lon < −117.2, lon > −86.7 en el Caribe).
  - Filtro simple por caja delimitadora de México por región; sin shapefile para no perder tiempo.
- La tienda SURESTE con lat ≈ 29.4 se descarta por incoherencia de región.

### 3.2 Geometría (pasos 01–05 del PDF)
1. `GeoDataFrame` con `points_from_xy(Longitud, Latitud)`, `crs=4326`.
2. `.to_crs(6372)`.
3. `buf_propias = propias.buffer(1000)`, `buf_comp = competencia.buffer(1000)`.
4. **Unión nacional de la competencia** (`union_all()`; *se hizo nacional y no por región porque hay rivales con etiqueta de región incoherente*) **antes** de intersectar. Así se evita contar dos veces cuando una tienda tiene varios competidores encima y el índice nunca supera 1.
5. `gpd.overlay(buf_propias, comp_unida, how='intersection')` → `area_traslape = geometry.area` (m²).

### 3.3 Índice y métricas (pasos 06–07)
- `indice = area_traslape / (π · 1000²)`; las tiendas sin traslape tienen índice 0.
- `n_competidores` a 2 km (distancia entre centros < 2 km = buffers que se tocan), vía `sjoin_nearest`/`sjoin` con buffer de 2 km. Da contexto ("3 rivales encima").
- Ranking descendente: **top 10 global** y **top 10 por región**.
- KPIs por región: % de tiendas con índice > 0, índice medio, **volumen en riesgo** (Σ Volumen × índice).

### 3.4 Segmentación para la recomendación
Matriz amenaza × volumen (corte en la mediana de volumen e índice > 0.5):

| | Volumen alto | Volumen bajo |
|---|---|---|
| **Amenaza alta** | **Defender** (lealtad, precio, servicio) | **Reevaluar** (reubicar / formato) |
| **Amenaza baja** | Mantener | Oportunidad de crecimiento |

La recomendación final se redacta con números reales: qué región concentra el volumen en riesgo y cuántas tiendas caen en "Defender".

### 3.5 Exportación
- Puntos (propias y competencia) **de vuelta a EPSG:4326**, coordenadas a 5 decimales.
- Polígonos de traslape **simplificados** (`simplify(25)`) y convertidos a 4326 para que el HTML pese poco (objetivo < 5 MB).
- Se escribe un `<script>const DATA = {...}</script>` dentro de la plantilla HTML.

---

## 4. Visualización (`zonas_batalla.html`) — ~25 min

Estilo tomado de `viz_zonas.html` (Playfair + IBM Plex, rojo = amenaza, fondo papel/oscuro).

**Layout (una pantalla, sin scroll en escritorio):**

```
┌──────────────────────────────────────────────────────────────┐
│ Zonas de batalla · ¿Dónde competimos cuerpo a cuerpo?        │
│ [Nacional] [Noroeste] [Noreste] [Sureste]   ← filtro región  │
├───────────┬───────────┬───────────┬──────────────────────────┤
│ % tiendas │ Índice    │ Volumen   │ Tiendas en "Defender"    │ ← KPIs
│ en batalla│ medio     │ en riesgo │                          │
├───────────────────────────────────┬──────────────────────────┤
│                                   │ Top 10 más amenazadas    │
│   MAPA (Leaflet, fondo oscuro)    │ ID · región · índice ▬▬  │
│   · propias coloreadas por índice │ (clic → zoom en el mapa) │
│   · competencia en gris/rojo      ├──────────────────────────┤
│   · polígonos de traslape en rojo │ Matriz amenaza×volumen   │
│                                   │ (conteos por cuadrante)  │
├───────────────────────────────────┴──────────────────────────┤
│ Recomendación estratégica (3–4 líneas, con cifras)           │
│ Nota metodológica: buffer 1 km · EPSG 6372 · N descartados   │
└──────────────────────────────────────────────────────────────┘
```

**Detalles técnicos:**
- Leaflet 1.9.4 desde cdnjs, `preferCanvas: true` (9.6k puntos fluidos).
- Teselas Esri Canvas (gris claro / gris oscuro según el tema). *CARTO se descartó: ahora exige API key.*
- Los polígonos de traslape solo se pintan al hacer zoom ≥ 10, para no saturar la vista nacional; en vista lejana solo se ven los puntos coloreados por índice.
- Popup por tienda: ID, CP, volumen, índice, n.º de competidores.
- Al cambiar de región se recalculan los KPIs y el top 10, y el mapa hace `fitBounds`.
- Responsivo: en móvil el panel derecho baja debajo del mapa.

---

## 5. Cronograma (60 min)

| Min | Tarea |
|---|---|
| 0–5 | `pip install geopandas`, esqueleto de `analisis.py` |
| 5–25 | Limpieza + buffers + overlay + índice + matriz; validar cifras en consola |
| 25–50 | Plantilla HTML: mapa, KPIs, top 10, filtro de región |
| 50–55 | Redactar la recomendación con las cifras finales |
| 55–60 | Revisión visual, peso del archivo, entrega |

**Recortes si falta tiempo (en este orden):** matriz amenaza×volumen como texto en vez de gráfico → sin polígonos de traslape (solo puntos coloreados) → sin clic-para-zoom en el top 10.

---

## 6. Riesgos

| Riesgo | Mitigación |
|---|---|
| `pip install geopandas` falla en Windows | Cálculo analítico con `numpy`: proyección manual a metros + traslape de círculos con `scipy.spatial.cKDTree` (aproxima la unión sumando lentes, con tope en 1). |
| `overlay` lento con 6k × 3.6k buffers | La unión previa por región lo reduce a 6k × 3 geometrías; debería tardar segundos. |
| HTML pesado | Simplificar polígonos, redondear coordenadas, exportar solo los traslapes con índice > 0. |

---

## 7. Entregables

- [x] `zonas_batalla.html` — tablero ejecutivo (el entregable). Se regenera con `python analisis.py` a partir de `plantilla_zonas.html`.
- [x] `analisis.py` — reproducibilidad (no se presenta, pero queda en la carpeta).
- [ ] Mapa por región ✔ · Top 10 con índice ✔ · Recomendación fundamentada ✔
