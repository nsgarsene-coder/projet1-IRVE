"""Tableau de bord analytique des IRVE — Département du Calvados (14)."""

import inspect
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd
import streamlit as st

from src.indicators import (
    comparer_departement_france,
    compute_kpis,
    mises_en_service_par_an,
    parts_operateurs,
    pdc_par_habitant,
)

st.set_page_config(
    page_title="IRVE Calvados (14) — Analyse territoriale",
    layout="wide",
)

IRVE_PATH = ROOT / "data" / "processed" / "irve_nettoye.parquet"
INSEE_PATH = ROOT / "data" / "raw" / "DS_POPULATIONS_REFERENCE_2023_data.csv"


def _categoriser_puissance(puissance: pd.Series) -> pd.Series:
    """Classe la puissance nominale (kW) selon les paliers standards IRVE."""
    p = pd.to_numeric(puissance, errors="coerce")
    result = pd.Series("Non renseignée", index=puissance.index, dtype="object")
    result[p < 7.4] = "Normale (< 7,4 kW)"
    result[(p >= 7.4) & (p <= 22)] = "Accélérée (7,4 - 22 kW)"
    result[(p > 22) & (p < 50)] = "Rapide (22 - 50 kW)"
    result[p >= 50] = "Haute puissance (>= 50 kW)"
    return result


@st.cache_data
def load_irve() -> pd.DataFrame:
    """Charge le jeu de données IRVE nettoyé et harmonise les variables analytiques."""
    df = pd.read_parquet(IRVE_PATH)

    if "puissance_nominale" in df.columns:
        df["puissance_nominale"] = pd.to_numeric(
            df["puissance_nominale"].astype(str).str.replace(",", ".", regex=False),
            errors="coerce",
        )

    insee_col = next(
        (c for c in ["code_insee", "code_insee_commune"] if c in df.columns),
        None,
    )
    if insee_col:
        df["code_insee"] = df[insee_col].astype(str).str.strip().str.zfill(5)
        df["code_departement"] = df["code_insee"].str[:2]
    elif "code_departement" in df.columns:
        df["code_departement"] = (
            df["code_departement"].astype(str).str.strip().str.zfill(2)
        )
    else:
        st.error(f"Aucune colonne géographique exploitable : {list(df.columns)}")
        st.stop()

    if (
        "annee_mise_en_service" not in df.columns
        and "date_mise_en_service" in df.columns
    ):
        dates = pd.to_datetime(df["date_mise_en_service"], errors="coerce")
        df["annee_mise_en_service"] = dates.dt.year

    if "categorie_puissance" not in df.columns and "puissance_nominale" in df.columns:
        df["categorie_puissance"] = _categoriser_puissance(df["puissance_nominale"])

    if "nom_commune" not in df.columns and "consolidated_commune" in df.columns:
        df["nom_commune"] = df["consolidated_commune"]

    return df


@st.cache_data
def load_population(df_irve: pd.DataFrame) -> pd.DataFrame:
    """Construit le référentiel démographique communal."""
    if "code_insee" in df_irve.columns and "population" in df_irve.columns:
        pop_parquet = (
            df_irve[["code_insee", "population"]]
            .dropna()
            .drop_duplicates(subset=["code_insee"])
        )
        if not pop_parquet.empty:
            pop_parquet["population"] = pd.to_numeric(
                pop_parquet["population"], errors="coerce"
            )
            return pop_parquet.dropna()

    if not INSEE_PATH.exists():
        return pd.DataFrame(columns=["code_insee", "population"])
    pop = pd.read_csv(INSEE_PATH, sep=";", dtype=str)
    geo_col = next((c for c in pop.columns if "GEO" in c.upper()), pop.columns[0])
    val_col = next(
        (c for c in pop.columns if "OBS_VALUE" in c.upper()), pop.columns[-1]
    )
    return pd.DataFrame(
        {
            "code_insee": pop[geo_col].str.strip().str.zfill(5),
            "population": pd.to_numeric(pop[val_col], errors="coerce"),
        }
    ).dropna()


st.title("Infrastructures de Recharge pour Véhicules Électriques — Calvados (14)")
st.caption(
    "Sources : consolidation nationale IRVE (data.gouv.fr) et recensement INSEE 2023."
)

if not IRVE_PATH.exists():
    st.error(
        f"Jeu de données introuvable : `{IRVE_PATH}`. "
        "Exécuter `python src/download.py` puis `python src/cleaning.py`."
    )
    st.stop()

df_france = load_irve()
df_pop = load_population(df_france)
df_14 = df_france[df_france["code_departement"] == "14"].copy()

# Paramètres de filtrage (TB-02)
st.sidebar.header("Périmètre d'analyse")

categories_dispo = sorted(df_14["categorie_puissance"].dropna().unique().tolist())
sel_categories = st.sidebar.multiselect(
    "Catégorie de puissance",
    options=categories_dispo,
    default=categories_dispo,
)

annees_valides = df_14["annee_mise_en_service"].dropna().astype(int)
annee_min = int(annees_valides.min()) if not annees_valides.empty else 2015
annee_max = int(annees_valides.max()) if not annees_valides.empty else 2026
sel_annees = st.sidebar.slider(
    "Année de mise en service",
    min_value=annee_min,
    max_value=annee_max,
    value=(annee_min, annee_max),
)

inclure_sans_date = st.sidebar.checkbox(
    "Inclure les points de charge sans date renseignée",
    value=True,
)

mask_cat = df_14["categorie_puissance"].isin(sel_categories)
mask_annee = df_14["annee_mise_en_service"].between(sel_annees[0], sel_annees[1])
if inclure_sans_date:
    mask_annee = mask_annee | df_14["annee_mise_en_service"].isna()

df_filtered = df_14[mask_cat & mask_annee].copy()

# Export des données filtrées (TB-08)
st.sidebar.divider()
csv_bytes = df_filtered.to_csv(index=False).encode("utf-8")
st.sidebar.download_button(
    label="Exporter la sélection (CSV)",
    data=csv_bytes,
    file_name="irve_calvados_filtre.csv",
    mime="text/csv",
)

# 1. Synthèse des indicateurs clés (TB-01)
pop_14 = (
    df_pop[df_pop["code_insee"].str.startswith("14")]["population"].sum()
    if not df_pop.empty
    else None
)

if "population" in inspect.signature(compute_kpis).parameters:
    kpis = compute_kpis(df_filtered, population=pop_14)
else:
    kpis = compute_kpis(df_filtered)

nb_pdc = kpis.get("nb_pdc", len(df_filtered))
nb_stations = kpis.get(
    "nb_stations",
    df_filtered["id_station_itinerance"].nunique()
    if "id_station_itinerance" in df_filtered.columns
    else 0,
)
part_rapide = kpis.get("part_rapide_pct", 0.0)
densite_val = kpis.get("pdc_pour_10k_hab")
if densite_val is None and pop_14 and pop_14 > 0:
    densite_val = nb_pdc / pop_14 * 10_000

c1, c2, c3, c4 = st.columns(4)
c1.metric("Points de charge (PDC)", f"{nb_pdc:,}".replace(",", " "))
c2.metric("Stations", f"{nb_stations:,}".replace(",", " "))
c3.metric("Part de charge rapide (>= 50 kW)", f"{part_rapide:.1f} %")
densite_txt = f"{densite_val:.1f}" if densite_val is not None else "N/A"
c4.metric("Densité (PDC / 10 000 hab.)", densite_txt)

st.divider()

# 2. Dynamique temporelle et benchmark national (TB-03, TB-04)
col_g1, col_g2 = st.columns(2)
with col_g1:
    st.subheader("L'accélération des déploiements s'observe à partir de 2021")
    evol = mises_en_service_par_an(df_filtered)
    if not evol.empty:
        if isinstance(evol, pd.Series):
            evol_chart = evol.to_frame(name="Nombre de PDC")
        else:
            evol_chart = evol.set_index("annee")[["nb_pdc"]].rename(
                columns={"nb_pdc": "Nombre de PDC"}
            )
        st.bar_chart(evol_chart, y_label="Nombre de PDC", x_label="Année")
    st.caption("Source : data.gouv.fr (IRVE consolidé, périmètre Calvados filtré).")

with col_g2:
    st.subheader("La croissance du Calvados suit la trajectoire nationale")
    params_comp = list(inspect.signature(comparer_departement_france).parameters.keys())
    if len(params_comp) >= 2:
        comp = comparer_departement_france(df_france, "14")
    else:
        comp = comparer_departement_france(df_france)

    if isinstance(comp, pd.DataFrame) and not comp.empty:
        if {"annee", "territoire", "indice_base_100"}.issubset(comp.columns):
            comp_pivot = comp.pivot(
                index="annee", columns="territoire", values="indice_base_100"
            )
        elif "annee" in comp.columns:
            comp_pivot = comp.set_index("annee")
        else:
            comp_pivot = comp
        st.line_chart(
            comp_pivot,
            y_label="Indice cumulé (base 100 en 2019)",
            x_label="Année",
        )
    st.caption("Source : data.gouv.fr (IRVE consolidé, Calvados vs France entière).")

# 3. Structure territoriale par puissance et concentration des opérateurs (EF-04)
col_g3, col_g4 = st.columns(2)

with col_g3:
    st.subheader("La haute puissance reste concentrée sur les pôles urbains majeurs")
    if "nom_commune" in df_filtered.columns and not df_filtered.empty:
        top_communes = df_filtered["nom_commune"].value_counts().head(10).index
        df_zone = df_filtered[df_filtered["nom_commune"].isin(top_communes)]
        pivot_zone = (
            df_zone.groupby(["nom_commune", "categorie_puissance"])["id_pdc_itinerance"]
            .nunique()
            .unstack(fill_value=0)
        )
        st.bar_chart(
            pivot_zone,
            horizontal=True,
            x_label="Nombre de PDC",
            y_label="Commune (Top 10)",
        )
    st.caption("Source : data.gouv.fr (IRVE consolidé, Top 10 communes du Calvados).")

with col_g4:
    st.subheader("Un nombre restreint d'opérateurs structure l'offre départementale")
    ops = parts_operateurs(df_filtered, top_n=8)
    if not ops.empty:
        ops_chart = ops.set_index("nom_operateur")[["part_pct"]].rename(
            columns={"part_pct": "Part des PDC (%)"}
        )
        st.bar_chart(
            ops_chart,
            horizontal=True,
            x_label="Part de marché (% de PDC)",
            y_label="Opérateur",
        )
    st.caption(
        "Source : data.gouv.fr (IRVE consolidé, regroupement AUTRES au-delà du top 8)."
    )

# 4. Maillage géographique et taux d'équipement communal (TB-07)
st.subheader("Distribution spatiale et taux d'équipement par commune")
tab_carte, tab_communes = st.tabs(["Carte des stations", "Classement communal"])

with tab_carte:
    lat_col = next(
        (c for c in ["latitude", "consolidated_latitude"] if c in df_filtered.columns),
        None,
    )
    lon_col = next(
        (
            c
            for c in ["longitude", "consolidated_longitude"]
            if c in df_filtered.columns
        ),
        None,
    )
    if lat_col and lon_col:
        df_map = (
            df_filtered[[lat_col, lon_col]]
            .apply(pd.to_numeric, errors="coerce")
            .dropna()
            .rename(columns={lat_col: "lat", lon_col: "lon"})
        )
        if not df_map.empty:
            st.map(df_map)
        else:
            st.info("Aucune coordonnée géographique valide pour la sélection courante.")
with tab_communes:
    if not df_pop.empty and "code_insee" in df_filtered.columns:
        df_pop_merge = df_pop.rename(columns={"code_insee": "code_insee_commune"})
        df_com_kpi = pdc_par_habitant(df_filtered, df_pop_merge)
        st.dataframe(df_com_kpi, use_container_width=True, hide_index=True)
    else:
        st.info(
            "Référentiel démographique INSEE indisponible pour le calcul par habitant."
        )

# 5. Limites méthodologiques et qualité des données (TB-05)
with st.expander("Limites méthodologiques et qualité des données"):
    st.markdown(
        """
        - **Complétude temporelle :** une fraction des points de charge consolidés ne comporte pas de date de mise en service valide ; ils sont intégrés aux effectifs globaux mais exclus des séries annuelles.
        - **Normalisation des acteurs :** les libellés d'opérateurs sont harmonisés en majuscules, mais des variantes de raison sociale ou de délégation peuvent subsister.
        - **Puissance nominale :** les analyses reposent sur la puissance nominale déclarée par l'aménageur et non sur la puissance délivrée en temps réel.
        """
    )
