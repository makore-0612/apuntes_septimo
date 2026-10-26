"""Zonas de batalla — U5 · Lab 2 · Equipo A.

Calcula el índice de amenaza competitiva por tienda propia (buffer 1 km,
EPSG 6372) y exporta los resultados a datos_zonas.json para el tablero HTML.
"""
import json
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

BASE = Path(__file__).parent
RADIO_M = 1000
CRS_GEO, CRS_MX = 4326, 6372
UMBRAL_AMENAZA = 0.5
REGIONES = ["NOROESTE", "NORESTE", "SURESTE"]

# Frontera norte aproximada (lon, lat) de Tijuana a Matamoros; se usa con un
# margen de 0.1° para no perder tiendas reales en ciudades fronterizas.
FRONTERA_LON = np.array([-117.12, -114.72, -114.81, -111.07, -108.21, -108.21, -106.53, -104.9,
                         -104.4, -103.2, -102.4, -101.4, -100.3, -99.5, -99.1, -97.14])
FRONTERA_LAT = np.array([32.53, 32.72, 32.49, 31.33, 31.33, 31.78, 31.78, 30.6,
                         29.6, 28.98, 29.8, 29.77, 28.3, 27.5, 26.4, 25.95])
MARGEN_FRONTERA = 0.1


# ── 3.1 Carga y limpieza ────────────────────────────────────────────────────
def cargar(nombre):
    df = pd.read_csv(BASE / nombre, encoding="utf-8-sig")
    df.columns = df.columns.str.strip()
    return df


def limpiar(df):
    """Devuelve (df_limpio, conteo de descartes por motivo)."""
    motivos = pd.Series("", index=df.index)
    sin_coord = df["Longitud"].isna() | df["Latitud"].isna()
    fuera_caja = ~sin_coord & ~(df["Longitud"].between(-117.2, -86.7) & df["Latitud"].between(14.5, 32.8))
    lim_norte = np.interp(df["Longitud"].fillna(0), FRONTERA_LON, FRONTERA_LAT, left=99, right=99)
    en_eeuu = ~sin_coord & ~fuera_caja & (df["Latitud"] > lim_norte + MARGEN_FRONTERA)
    region_incoherente = ~sin_coord & ~fuera_caja & ~en_eeuu & (df["Region"] == "SURESTE") & (df["Latitud"] > 23)

    motivos[sin_coord] = "sin coordenadas"
    motivos[fuera_caja] = "fuera de México (mar / coordenada inválida)"
    motivos[en_eeuu] = "al norte de la frontera"
    motivos[region_incoherente] = "región incoherente"
    descartes = motivos[motivos != ""].value_counts().to_dict()
    return df[motivos == ""].reset_index(drop=True), descartes


def a_geo(df):
    gdf = gpd.GeoDataFrame(df, geometry=gpd.points_from_xy(df["Longitud"], df["Latitud"]), crs=CRS_GEO)
    return gdf.to_crs(CRS_MX)


propias_raw, comp_raw = cargar("coordenadas_tiendas.csv"), cargar("coordenadas_competencia.csv")
propias_df, desc_propias = limpiar(propias_raw)
comp_df, desc_comp = limpiar(comp_raw)
propias, comp = a_geo(propias_df), a_geo(comp_df)

# ── 3.2 Geometría ───────────────────────────────────────────────────────────
buf_propias = propias[["ID", "Region", "geometry"]].copy()
buf_propias["geometry"] = propias.buffer(RADIO_M)

# Unión nacional de la competencia (no por región: hay rivales etiquetados en
# una región que caen geográficamente junto a tiendas de otra). Al explotar la
# unión quedan polígonos disjuntos, así que sumar intersecciones no duplica área.
comp_union = gpd.GeoDataFrame(geometry=[comp.buffer(RADIO_M).union_all()], crs=CRS_MX).explode(index_parts=False)

traslapes = gpd.overlay(buf_propias, comp_union, how="intersection", keep_geom_type=True)
traslapes = traslapes.dissolve(by="ID", as_index=False)
traslapes["area_traslape_m2"] = traslapes.area

# ── 3.3 Índice y métricas ───────────────────────────────────────────────────
propias = propias.merge(traslapes[["ID", "area_traslape_m2"]], on="ID", how="left")
propias["area_traslape_m2"] = propias["area_traslape_m2"].fillna(0)
propias["area_buffer_m2"] = buf_propias.area.values
propias["indice"] = (propias["area_traslape_m2"] / propias["area_buffer_m2"]).clip(upper=1)

# Rivales con buffer que toca el propio: centros a menos de 2 radios.
vecinos = gpd.sjoin(propias[["ID", "geometry"]], comp[["geometry"]], predicate="dwithin", distance=2 * RADIO_M)
propias["n_competidores"] = propias["ID"].map(vecinos.groupby("ID").size()).fillna(0).astype(int)

propias["volumen_riesgo"] = propias["Volumen"] * propias["indice"]
# Muchas tiendas saturan el índice en 1; se desempata por número de rivales y
# luego por volumen (lo que está en juego).
ORDEN = ["indice", "n_competidores", "Volumen"]
propias = propias.sort_values(ORDEN, ascending=False).reset_index(drop=True)
propias["rank"] = np.arange(1, len(propias) + 1)

# ── 3.4 Segmentación amenaza × volumen ──────────────────────────────────────
MEDIANA_VOL = float(propias["Volumen"].median())
alta_amenaza = propias["indice"] > UMBRAL_AMENAZA
alto_volumen = propias["Volumen"] >= MEDIANA_VOL
propias["cuadrante"] = np.select(
    [alta_amenaza & alto_volumen, alta_amenaza & ~alto_volumen, ~alta_amenaza & alto_volumen],
    ["Defender", "Reevaluar", "Mantener"],
    default="Crecer",
)


def kpis(df):
    return {
        "n_tiendas": int(len(df)),
        "n_en_batalla": int((df["indice"] > 0).sum()),
        "pct_en_batalla": round(float((df["indice"] > 0).mean()), 4),
        "n_alta_amenaza": int((df["indice"] > UMBRAL_AMENAZA).sum()),
        "indice_medio": round(float(df["indice"].mean()), 4),
        "indice_medio_en_batalla": round(float(df.loc[df["indice"] > 0, "indice"].mean()), 4),
        "volumen_total": round(float(df["Volumen"].sum()), 2),
        "volumen_riesgo": round(float(df["volumen_riesgo"].sum()), 2),
        "pct_volumen_riesgo": round(float(df["volumen_riesgo"].sum() / df["Volumen"].sum()), 4),
        "cuadrantes": df["cuadrante"].value_counts().reindex(["Defender", "Reevaluar", "Mantener", "Crecer"], fill_value=0).astype(int).to_dict(),
        "n_indice_1": int((df["indice"] >= 0.999).sum()),
        "top10": df.head(10)["ID"].astype(str).tolist(),
    }


resumen = {"NACIONAL": kpis(propias)}
resumen.update({r: kpis(propias[propias["Region"] == r]) for r in REGIONES})
resumen["NACIONAL"]["n_competidores"] = int(len(comp))
for r in REGIONES:
    resumen[r]["n_competidores"] = int((comp["Region"] == r).sum())

# ── 3.5 Exportación ─────────────────────────────────────────────────────────
propias_geo = propias.to_crs(CRS_GEO)
comp_geo = comp.to_crs(CRS_GEO)

traslapes_geo = traslapes[["ID", "geometry"]].copy()
traslapes_geo["geometry"] = traslapes_geo.simplify(25)
traslapes_geo = traslapes_geo.to_crs(CRS_GEO)
traslapes_geo["geometry"] = traslapes_geo.set_precision(1e-5)
traslapes_geo["ID"] = traslapes_geo["ID"].astype(str)
traslapes_geo = traslapes_geo.merge(propias[["ID", "indice"]].astype({"ID": str}), on="ID")
traslapes_geo["indice"] = traslapes_geo["indice"].round(3)

CAMPOS_PROPIAS = ["ID", "Region", "lon", "lat", "CP", "Volumen", "indice", "n_competidores", "cuadrante", "rank"]
CAMPOS_COMP = ["ID", "Region", "lon", "lat", "Volumen"]

datos = {
    "meta": {
        "radio_m": RADIO_M,
        "epsg": CRS_MX,
        "umbral_amenaza": UMBRAL_AMENAZA,
        "mediana_volumen": round(MEDIANA_VOL, 2),
        "registros_originales": {"propias": int(len(propias_raw)), "competencia": int(len(comp_raw))},
        "descartes": {"propias": desc_propias, "competencia": desc_comp},
    },
    "resumen": resumen,
    "campos_propias": CAMPOS_PROPIAS,
    "propias": [
        [str(r.ID), r.Region, round(r.geometry.x, 5), round(r.geometry.y, 5), str(r.CP),
         round(float(r.Volumen), 2), round(float(r.indice), 4), int(r.n_competidores), r.cuadrante, int(r.rank)]
        for r in propias_geo.itertuples()
    ],
    "campos_competencia": CAMPOS_COMP,
    "competencia": [
        [str(r.ID), r.Region, round(r.geometry.x, 5), round(r.geometry.y, 5), round(float(r.Volumen), 2)]
        for r in comp_geo.itertuples()
    ],
    "traslapes": json.loads(traslapes_geo.to_json(drop_id=True)),
}

salida = BASE / "datos_zonas.json"
datos_json = json.dumps(datos, ensure_ascii=False, separators=(",", ":"))
salida.write_text(datos_json, encoding="utf-8")

# Tablero: la plantilla recibe los datos embebidos y queda en un solo archivo.
plantilla = (BASE / "plantilla_zonas.html").read_text(encoding="utf-8")
tablero = BASE / "zonas_batalla.html"
tablero.write_text(plantilla.replace("__DATOS__", datos_json.replace("</", "<\\/")), encoding="utf-8")

# ── Resumen en consola ──────────────────────────────────────────────────────
sys.stdout.reconfigure(encoding="utf-8")
print(f"Descartes propias: {desc_propias}")
print(f"Descartes competencia: {desc_comp}")
print(f"Propias: {len(propias)} · Competencia: {len(comp)} · Traslapes: {len(traslapes)}")
print(f"Índice máx: {propias['indice'].max():.3f} · mediana volumen: {MEDIANA_VOL:.2f}\n")
tabla = pd.DataFrame({k: {m: v for m, v in d.items() if m not in ("top10", "cuadrantes")} | d["cuadrantes"]
                      for k, d in resumen.items()})
print(tabla.to_string(), "\n")
print("Top 10 nacional:")
print(propias.head(10)[["rank", "ID", "Region", "CP", "Volumen", "indice", "n_competidores", "cuadrante"]].to_string(index=False))
print(f"\n{salida.name}: {salida.stat().st_size / 1e6:.2f} MB · {tablero.name}: {tablero.stat().st_size / 1e6:.2f} MB")
