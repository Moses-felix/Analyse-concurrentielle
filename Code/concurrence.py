# -*- coding: utf-8 -*-
"""
Générateur de données pour le tableau de bord « Analyse concurrentielle dynamique » (QuickBite).

Les données sont SIMULÉES. QuickBite et ses 4 concurrents (Delivio, Urbeat, Gourmio, Platéo) sont
des entreprises fictives : aucune donnée ne concerne une entreprise réelle.

Stable : chaque jour et chaque entreprise ont leur propre graine aléatoire et les séries sont
calculées depuis une date de départ fixe. Relancer le générateur un autre jour ne change pas le
passé : la fenêtre glissante (par défaut les 91 derniers jours) avance simplement d'un jour.

Cohérence garantie (vérifiée par controles()) :
  - parts de marché hebdomadaires = part des commandes de la semaine, somme = 100 %
  - part de voix quotidienne = part des mentions du jour, somme = 100 %
  - mentions positives + négatives + neutres = mentions du jour ; sentiment = (positives + ½ neutres) / total
  - installations totales cumulées = installations initiales + somme des téléchargements (jamais en baisse)
  - classement App Store cohérent avec les téléchargements du jour (plus de téléchargements = meilleur rang)
  - abonnés des réseaux sociaux en croissance continue
  - offres d'emploi = livreurs + tech + opérations ; budget proportionnel
  - notes entre 1 et 5, taux entre 0 et 1, délais positifs
  - chaque actualité a un effet visible (pic de téléchargements, hausse des commandes, baisse de frais…)
"""
from __future__ import annotations

import datetime as dt
import zlib

import numpy as np
import pandas as pd

DEBUT = dt.date(2025, 1, 1)
ENTREPRISES = ["QuickBite", "Delivio", "Urbeat", "Gourmio", "Platéo"]
# profil : commandes/jour, croissance annuelle, restaurants, couverture (mi²), note clients, délai (min),
#          frais livraison ($), frais service, panier moyen ($), notoriété (abonnés réseaux), installs initiaux
PROFIL = {
    "QuickBite": dict(cmd=62000, croiss=0.35, resto=15000, couv=250, note=4.3, delai=30.5, frais=3.9, service=0.118,
                      panier=31.0, notoriete=0.55, installs=210000, villes=85),
    "Delivio":   dict(cmd=108000, croiss=0.06, resto=18500, couv=320, note=4.1, delai=28.0, frais=3.1, service=0.148,
                      panier=27.0, notoriete=1.25, installs=820000, villes=160),
    "Urbeat":    dict(cmd=95000, croiss=0.04, resto=17200, couv=300, note=4.4, delai=29.0, frais=3.4, service=0.128,
                      panier=28.5, notoriete=1.00, installs=640000, villes=140),
    "Gourmio":   dict(cmd=70000, croiss=-0.05, resto=12500, couv=210, note=4.0, delai=33.0, frais=4.2, service=0.100,
                      panier=33.0, notoriete=0.75, installs=420000, villes=100),
    "Platéo":    dict(cmd=56000, croiss=0.00, resto=11200, couv=188, note=4.2, delai=31.5, frais=3.3, service=0.140,
                      panier=27.5, notoriete=0.45, installs=150000, villes=75),
}
JOUR_SEMAINE = np.array([0.92, 0.90, 0.95, 1.00, 1.12, 1.18, 1.03])        # lundi … dimanche
METRIQUES = ["Opérations", "Prix", "Réseaux sociaux", "Application", "Actualités"]
ACTUALITES = [  # type, description, effet {variable: multiplicateur}, durée (jours), impact
    ("Campagne marketing", "Lancement d'une grande campagne publicitaire nationale", {"telech": 1.9, "mentions": 1.6}, 10, 8.1),
    ("Partenariat", "Partenariat avec une chaîne de supermarchés", {"cmd": 1.06, "resto": 1.03}, 30, 7.2),
    ("Lancement produit", "Prévision du délai de livraison par l'IA", {"telech": 1.4, "delai": 0.93}, 20, 6.8),
    ("Guerre des prix", "Livraison offerte pendant deux semaines", {"frais": 0.55, "cmd": 1.08}, 14, 7.5),
    ("Expansion", "Ouverture de 15 nouvelles villes", {"couv": 1.04, "resto": 1.04, "cmd": 1.04}, 45, 7.8),
    ("Levée de fonds", "Levée de fonds de 400 M$", {"emplois": 1.8}, 30, 8.5),
    ("Mise à jour", "Suivi de commande en temps réel", {"note_app": 1.03, "telech": 1.2}, 20, 5.8),
    ("Mauvaise presse", "Polémique sur les conditions de travail des livreurs", {"sentiment": 0.85, "mentions": 1.7}, 12, -5.5),
    ("Panne", "Panne de l'application pendant plusieurs heures", {"note_app": 0.96, "cmd": 0.93, "sentiment": 0.9}, 4, -4.2),
]


def _rng(graine, *cle):
    """Générateur aléatoire propre à une clé (les textes sont convertis en nombres stables)."""
    return np.random.default_rng([graine, *[zlib.crc32(c.encode()) if isinstance(c, str) else int(c) for c in cle]])


def _actualites(fin: dt.date, graine: int) -> list[dict]:
    """Environ une actualité tous les 9 jours, tirée jour par jour (stable)."""
    evts, j = [], DEBUT
    while j <= fin:
        r = _rng(graine, 7, j.toordinal())
        if r.random() < 1 / 9:
            typ, desc, effet, duree, impact = ACTUALITES[int(r.integers(len(ACTUALITES)))]
            evts.append(dict(date=j, company=ENTREPRISES[int(r.integers(len(ENTREPRISES)))], event_type=typ,
                             description=desc, effet=effet, duree=duree,
                             impact_score=round(impact + float(r.normal(0, 0.4)), 1)))
        j += dt.timedelta(days=1)
    return evts


def generer(date_fin: dt.date | None = None, nb_jours: int = 91, graine: int = 11) -> dict[str, pd.DataFrame]:
    """Renvoie les 8 tables du classeur, sur les nb_jours jours se terminant à date_fin (incluse)."""
    fin = date_fin or (dt.date.today() - dt.timedelta(days=1))
    jours = pd.date_range(DEBUT, fin, freq="D")
    evts = _actualites(fin, graine)
    n = len(jours)
    S = {}                                                     # séries quotidiennes par entreprise
    for k, e in enumerate(ENTREPRISES):
        p = PROFIL[e]
        bruit = lambda cle, sd=1.0: np.array([_rng(graine, k, cle, d.toordinal()).normal(0, sd) for d in jours])
        marche = lambda cle, sd: np.cumsum(bruit(cle, sd))     # marche aléatoire stable
        t = np.arange(n) / 365.25
        effet = {v: np.ones(n) for v in ("cmd", "telech", "mentions", "frais", "delai", "resto", "couv", "emplois",
                                          "note_app", "sentiment")}
        for ev in evts:
            if ev["company"] != e: continue
            i0 = (pd.Timestamp(ev["date"]) - jours[0]).days
            for v, m in ev["effet"].items():
                fade = np.clip(1 - (np.arange(n) - i0) / ev["duree"], 0, 1) * (np.arange(n) >= i0)
                persist = v in ("resto", "couv")                  # effets durables
                effet[v] *= 1 + (m - 1) * (np.where(np.arange(n) >= i0, 1, 0) if persist else fade)
        tendance = (1 + p["croiss"]) ** t
        cmd = p["cmd"] * tendance * JOUR_SEMAINE[jours.weekday] * np.exp(0.04 * bruit("cmd")) * effet["cmd"]
        S[e] = dict(
            orders_per_day=np.round(cmd).astype(int),
            restaurant_partners=np.round(p["resto"] * (1 + 0.6 * p["croiss"]) ** t * (1 + 0.004 * marche("resto", 1)) * effet["resto"]).astype(int),
            active_drivers=np.round(cmd / 8.5 * np.exp(0.03 * bruit("drv"))).astype(int),
            coverage_area_sq_miles=np.round(p["couv"] * (1 + 0.3 * max(p["croiss"], 0)) ** t * effet["couv"], 1),
            avg_delivery_time_min=np.round(np.clip(p["delai"] * (1 - 0.05 * max(p["croiss"], 0) * t) * JOUR_SEMAINE[jours.weekday] ** 0.8
                                                   * effet["delai"] + 1.2 * bruit("delai"), 15, 60), 1),
            customer_rating=np.round(np.clip(p["note"] + 0.12 * bruit("note"), 1, 5), 1),
            avg_delivery_fee=np.round(np.clip((p["frais"] + 0.05 * marche("frais", 1) / np.sqrt(n / 30 + 1)) * effet["frais"], 0.99, 7.99), 2),
            service_fee_percentage=np.round(np.clip(p["service"] + 0.003 * bruit("serv"), 0.05, 0.25), 3),
            surge_pricing_frequency=np.round(np.clip(0.22 * JOUR_SEMAINE[jours.weekday] ** 3 + 0.03 * bruit("surge"), 0.02, 0.8), 3),
            avg_order_value=np.round(np.clip(p["panier"] * (1 + 0.04 * bruit("panier")), 10, 80), 2),
            discount_frequency=np.round(np.clip(0.25 + 0.05 * bruit("remise") + (0.15 if e == "QuickBite" else 0) * (effet["cmd"] > 1.0), 0.05, 0.6), 3),
            telech=np.round(cmd * 0.011 * (1.6 if e == "QuickBite" else 1.0) * np.exp(0.12 * bruit("telech")) * effet["telech"]).astype(int),
            app_store_rating=np.round(np.clip((p["note"] + 0.1 + 0.03 * marche("appnote", 1) / np.sqrt(n / 60 + 1)) * effet["note_app"], 1, 5), 2),
            mentions=np.round(9000 * p["notoriete"] * np.exp(0.15 * bruit("ment")) * effet["mentions"]).astype(int),
            sentiment=np.clip(0.70 + 0.04 * bruit("sent") + (0.05 if e in ("QuickBite", "Urbeat") else 0), 0.3, 0.97) * effet["sentiment"],
            daily_posts=np.clip(np.round(6 + 2 * bruit("posts")), 2, 12).astype(int),
            hashtag_mentions=np.round(np.clip(450 * p["notoriete"] * np.exp(0.2 * bruit("hash")), 50, 2000)).astype(int),
            twitter_engagement_rate=np.round(np.clip(0.025 + 0.008 * bruit("tw"), 0.005, 0.1), 4),
            instagram_engagement_rate=np.round(np.clip(0.045 + 0.012 * bruit("ig"), 0.005, 0.15), 4),
            tiktok_engagement_rate=np.round(np.clip(0.085 + 0.02 * bruit("tt"), 0.01, 0.25), 4),
            emplois=effet["emplois"],
        )
        s = S[e]
        s["daily_reviews"] = np.round(s["telech"] * 0.11 * np.exp(0.2 * bruit("avis"))).astype(int)
        s["total_installs_estimate"] = p["installs"] + np.cumsum(s["telech"])
        base_ab = {"twitter_followers": 330000, "instagram_followers": 440000, "tiktok_followers": 230000}
        for col, b in base_ab.items():
            croiss_j = np.clip(35 * p["notoriete"] * (1 + p["croiss"]) + 25 * bruit(col), 0, None)
            s[col] = np.round(b * p["notoriete"] + np.cumsum(croiss_j)).astype(int)

    # ---- grandeurs relatives entre entreprises (même jour)
    mentions = np.vstack([S[e]["mentions"] for e in ENTREPRISES])
    telech = np.vstack([S[e]["telech"] for e in ENTREPRISES])
    rang = (-telech).argsort(axis=0).argsort(axis=0)            # 0 = plus de téléchargements
    for k, e in enumerate(ENTREPRISES):
        s = S[e]
        s["share_of_voice"] = mentions[k] / mentions.sum(axis=0)
        r = np.array([_rng(graine, k, 99, d.toordinal()).integers(0, 3) for d in jours])
        s["app_ranking_food"] = 1 + rang[k] * 3 + r            # rangs distincts entre entreprises
        pos = np.round(s["mentions"] * s["sentiment"] * 0.8).astype(int)
        neg = np.round(s["mentions"] * (1 - s["sentiment"]) * 0.8).astype(int)
        neu = s["mentions"] - pos - neg
        s["positive_mentions"], s["negative_mentions"], s["neutral_mentions"] = pos, neg, neu
        s["sentiment_score"] = np.round((pos + 0.5 * neu) / s["mentions"], 3)

    # ---- fenêtre
    i0 = max(0, n - nb_jours)
    fen = jours[i0:]
    def table(cols):
        lignes = []
        for i, d in enumerate(fen, start=i0):
            for e in ENTREPRISES:
                lignes.append({"date": d, "real_date": d, "company": e, **{c: S[e][c][i] for c in cols}})
        return pd.DataFrame(lignes)

    ops = table(["avg_delivery_time_min", "restaurant_partners", "active_drivers", "coverage_area_sq_miles",
                 "orders_per_day", "customer_rating"])
    app = table(["telech", "app_store_rating", "daily_reviews", "app_ranking_food", "total_installs_estimate"]) \
        .rename(columns={"telech": "daily_app_downloads"})
    prix = table(["avg_delivery_fee", "service_fee_percentage", "surge_pricing_frequency", "avg_order_value", "discount_frequency"])
    marque = table(["twitter_followers", "instagram_followers", "tiktok_followers", "twitter_engagement_rate",
                    "instagram_engagement_rate", "tiktok_engagement_rate", "daily_posts", "hashtag_mentions",
                    "sentiment_score", "mentions", "share_of_voice", "positive_mentions", "negative_mentions",
                    "neutral_mentions"]).rename(columns={"mentions": "daily_mentions", "real_date": "real date"})
    marque["share_of_voice"] = marque.share_of_voice.round(4)

    # parts de marché hebdomadaires (semaines qui commencent au 1er jour de la fenêtre)
    ops["semaine"] = (ops.real_date - fen[0]).dt.days // 7
    hebdo = ops.groupby(["semaine", "company"]).orders_per_day.sum().reset_index()
    hebdo["market_share"] = hebdo.orders_per_day / hebdo.groupby("semaine").orders_per_day.transform("sum")
    hebdo["week_date"] = [(fen[0] + pd.Timedelta(days=7 * w)).date() for w in hebdo.semaine]
    part = hebdo[["week_date", "company", "market_share"]].assign(market_share=lambda x: x.market_share.round(4))
    # corrige l'arrondi pour que chaque semaine fasse exactement 100 %
    for w, g in part.groupby("week_date"):
        i = g.market_share.idxmax(); part.loc[i, "market_share"] = round(part.loc[i, "market_share"] + 1 - g.market_share.sum(), 4)
    ops = ops.drop(columns="semaine")

    # recrutement : une ligne par semaine (même date que le début de semaine des parts de marché)
    rec = []
    for w, d in enumerate(fen[::7]):
        i = i0 + w * 7
        for k, e in enumerate(ENTREPRISES):
            r = _rng(graine, k, 55, d.toordinal()); p = PROFIL[e]
            besoin = S[e]["orders_per_day"][i] / 1000 * (1 + max(p["croiss"], 0)) * S[e]["emplois"][i]
            drv = int(round(besoin * 0.9 * np.exp(r.normal(0, 0.15))))
            tech = int(round(besoin * 0.12 * np.exp(r.normal(0, 0.2))))
            opr = int(round(besoin * 0.12 * np.exp(r.normal(0, 0.2))))
            villes = int(round(p["villes"] * (1 + max(p["croiss"], 0) * 0.5) ** ((d.date() - DEBUT).days / 365.25)))
            rec.append(dict(week_ending=d, real_date=d, company=e, new_job_postings=drv + tech + opr, active_cities=villes,
                            driver_job_postings=drv, tech_job_postings=tech, operations_job_postings=opr,
                            estimated_hiring_budget=int(round((drv * 38000 + tech * 140000 + opr * 75000) * np.exp(r.normal(0, 0.05))))))
    rec = pd.DataFrame(rec)

    ev = pd.DataFrame([dict(date=pd.Timestamp(x["date"]), real_date=pd.Timestamp(x["date"]), company=x["company"],
                            event_type=x["event_type"], description=x["description"], impact_score=x["impact_score"])
                       for x in evts if pd.Timestamp(x["date"]) >= fen[0]])
    if ev.empty:
        ev = pd.DataFrame(columns=["date", "real_date", "company", "event_type", "description", "impact_score"])
    analyse = pd.DataFrame({"real_date": [d.date() for d in fen[:5]], "Metrics": METRIQUES})
    return {"brand_health": marque, "analysis_metrics": analyse, "app_metrics": app, "company_events": ev,
            "company_hiring": rec, "company_operations": ops, "company_pricing": prix, "market_share": part}


def controles(t: dict, afficher=True) -> bool:
    o, a, b, m, r, p = (t[k] for k in ("company_operations", "app_metrics", "brand_health", "market_share",
                                       "company_hiring", "company_pricing"))
    inst = a.sort_values("real_date").groupby("company").total_installs_estimate.apply(lambda s: s.is_monotonic_increasing)
    regles = {
        "5 entreprises chaque jour": (o.groupby("real_date").company.nunique() == 5).all(),
        "Aucune entreprise réelle": set(o.company) == set(ENTREPRISES),
        "Parts de marché : 100 % chaque semaine": (m.groupby("week_date").market_share.sum().round(4) == 1).all(),
        "Part de voix : 100 % chaque jour": (b.groupby("date").share_of_voice.sum().round(2) == 1).all(),
        "Mentions = positives + négatives + neutres": (b.positive_mentions + b.negative_mentions + b.neutral_mentions == b.daily_mentions).all(),
        "Installations totales jamais en baisse": inst.all(),
        "Classements distincts chaque jour": (a.groupby("real_date").app_ranking_food.nunique() == 5).all(),
        "Meilleur classement = plus de téléchargements": (a.loc[a.groupby("real_date").app_ranking_food.idxmin()].daily_app_downloads.values
                                                          == a.groupby("real_date").daily_app_downloads.max().values).all(),
        "Offres = livreurs + tech + opérations": (r.new_job_postings == r.driver_job_postings + r.tech_job_postings + r.operations_job_postings).all(),
        "Notes entre 1 et 5": o.customer_rating.between(1, 5).all() and a.app_store_rating.between(1, 5).all(),
        "Taux entre 0 et 1": all(p[c].between(0, 1).all() for c in ("service_fee_percentage", "surge_pricing_frequency", "discount_frequency")),
        "Valeurs positives": (o[["avg_delivery_time_min", "orders_per_day", "active_drivers"]] > 0).all().all(),
        "Dates de recrutement présentes dans les données quotidiennes": r.real_date.isin(o.real_date).all(),
        "Dates d'actualités présentes dans les données quotidiennes": t["company_events"].real_date.isin(o.real_date).all(),
    }
    if afficher:
        for k, v in regles.items(): print(("OK    " if v else "ÉCHEC "), k)
    if not all(regles.values()):
        raise ValueError("Données incohérentes : " + ", ".join(k for k, v in regles.items() if not v))
    return True


def exporter_excel(t: dict, chemin):
    with pd.ExcelWriter(chemin, engine="openpyxl") as xl:
        for nom, df in t.items():
            df.to_excel(xl, sheet_name=nom, index=False)
