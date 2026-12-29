import pandas as pd
import pytest

from src import indicators


def donnees_exemple():
    irve = pd.DataFrame(
        {
            "code_insee_commune": ["14001", "14001", "14001", "14000"],
            "id_pdc_itinerance": ["p1", "p2", "p2", "p3"],
        }
    )
    population = pd.DataFrame(
        {"code_insee_commune": ["14001", "14002"], "population": [5000, 20000]}
    )
    return irve, population


def test_pdc_par_habitant_compte_un_doublon_une_seule_fois():
    irve, population = donnees_exemple()
    resultat = indicators.pdc_par_habitant(irve, population)
    par_commune = resultat.set_index("code_insee_commune")
    assert par_commune.loc["14001", "nb_pdc"] == 2
    assert par_commune.loc["14001", "pdc_10000"] == pytest.approx(4.0)


def test_pdc_par_habitant_commune_sans_borne_vaut_zero():
    irve, population = donnees_exemple()
    resultat = indicators.pdc_par_habitant(irve, population)
    par_commune = resultat.set_index("code_insee_commune")
    assert par_commune.loc["14002", "nb_pdc"] == 0
    assert par_commune.loc["14002", "pdc_10000"] == pytest.approx(0.0)


def test_pdc_par_habitant_ignore_un_code_hors_communes():
    irve, population = donnees_exemple()
    resultat = indicators.pdc_par_habitant(irve, population)
    assert len(resultat) == 2


def donnees_acces():
    return pd.DataFrame(
        {
            "implantation_station": [
                "Voirie",
                "Parking public",
                "Parking public",
                "Voirie",
            ],
            "condition_acces": [
                "Accès libre",
                "Accčs libre",
                "Accès réservé",
                "Accès libre",
            ],
            "horaires": ["24/7", " 24/7", "24/7", "Mo-Fr 08:00-18:00"],
            "paiement_cb": [True, True, True, None],
        }
    )


def test_criteres_acces_tolere_accents_abimes_et_espaces():
    criteres = indicators.criteres_acces(donnees_acces())
    assert criteres.loc[1, "accessible_a_tous"]


def test_criteres_acces_exclut_acces_reserve():
    criteres = indicators.criteres_acces(donnees_acces())
    assert not criteres.loc[2, "accessible_a_tous"]


def test_criteres_acces_part_accessible():
    criteres = indicators.criteres_acces(donnees_acces())
    assert criteres["accessible_a_tous"].mean() == pytest.approx(0.5)
    assert criteres["voirie"].sum() == 2


def donnees_q3():
    return pd.DataFrame(
        {
            "id_pdc_itinerance": ["a", "a", "b", "c", "d", "e"],
            "code_insee_commune": ["14118", "14118", "14118", "75056", None, "14001"],
            "date_mise_en_service": [
                "2019-05-01",
                "2019-05-01",
                "2021-02-01",
                "2017-07-01",
                "2021-09-01",
                None,
            ],
        }
    )


def test_mises_en_service_par_an_compte_les_pdc_distincts_et_comble_les_trous():
    par_an = indicators.mises_en_service_par_an(donnees_q3())
    assert par_an.to_dict() == {2017: 1, 2018: 0, 2019: 1, 2020: 0, 2021: 2}


def test_comparer_departement_france():
    table = indicators.comparer_departement_france(donnees_q3(), "14")
    assert table.loc[2021, "departement"] == 1
    assert table.loc[2021, "france"] == 2
    assert table.loc[2021, "part_departement_pct"] == pytest.approx(50)
    assert table.loc[2017, "departement"] == 0
    assert table.loc[2020, "departement"] == 0
    assert table.index.is_monotonic_increasing


def test_tester_h2_compare_les_moyennes_annuelles():
    par_an = pd.Series({2018: 1, 2019: 1, 2020: 1, 2021: 1, 2022: 2, 2023: 2})
    res = indicators.tester_h2(par_an, annee_en_cours=2026)
    assert res["moyenne_avant"] == 1
    assert res["moyenne_apres"] == 1  # 2024 et 2025 absentes comptent pour 0
    assert res["confirmee"] is False


def test_tester_h2_refuse_une_annee_incomplete():
    with pytest.raises(ValueError):
        indicators.tester_h2(
            pd.Series(dtype=int), apres=(2022, 2026), annee_en_cours=2026
        )


def test_classe_puissance_bornes():
    p = pd.Series(["7.4", "22", "22.1", "149.9", "150", "0", None, "abc"])
    res = indicators.classe_puissance(p).tolist()
    assert res[:5] == ["lente", "lente", "rapide", "rapide", "ultra-rapide"]
    assert pd.isna(res[5]) and pd.isna(res[6]) and pd.isna(res[7])


def test_repartition_classes_puissance():
    df = pd.DataFrame({"puissance_kw": ["7", "22", "50", "150", "350", None]})
    res = indicators.repartition_classes_puissance(df)
    assert res["points_de_charge"].tolist() == [2, 1, 2]
    assert res["part_%"].tolist() == [40.0, 20.0, 40.0]


def test_parts_operateurs():
    df_test = pd.DataFrame(
        {
            "nom_operateur": ["Izivia", "IZIVIA ", " izivia", "OpB", None],
            "id_pdc_itinerance": ["PDC1", "PDC2", "PDC3", "PDC4", "PDC5"],
        }
    )
    res = indicators.parts_operateurs(df_test, top_n=2)
    assert list(res.columns) == ["nom_operateur", "nb_pdc", "part_pct"]
    assert res.iloc[0]["nom_operateur"] == "IZIVIA"
    assert res.iloc[0]["nb_pdc"] == 3
    assert res.iloc[0]["part_pct"] == 60.0
    assert res.iloc[-1]["nom_operateur"] == "AUTRES"
    assert res["part_pct"].sum() == 100.0
