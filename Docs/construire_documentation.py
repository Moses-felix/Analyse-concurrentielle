# -*- coding: utf-8 -*-
"""
Construit la documentation PDF en français et en anglais :
    Docs/Documentation_Analyse_concurrentielle_FR.pdf
    Docs/Documentation_Analyse_concurrentielle_EN.pdf

Les captures d'écran sont lues dans le dossier Ecrans du projet :
    00_couverture.png (facultatif), 01_operations.png, 02_prix.png, 03_reseaux_sociaux.png, 04_application.png, 05_actualites.png
Une capture absente est remplacée par un cadre « capture à ajouter ».
Relancez le script après avoir ajouté ou mis à jour vos captures :
    python Docs/construire_documentation.py           (FR + EN)
    python Docs/construire_documentation.py en        (une seule langue)
Nécessite : pip install reportlab pillow pandas openpyxl
"""
import datetime as dt
import os
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image as RLImage, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer,
                                Table, TableStyle)

ICI = Path(__file__).resolve().parent
PROJET = ICI.parent
ECRANS, IMAGES = PROJET / "Ecrans", PROJET / "Images"
AUTEUR = "Moise HOUNMENOU"
LANGUE = "fr"   # langue du PDF en cours de construction


def L(fr, en):
    """Texte dans la langue du PDF en cours."""
    return fr if LANGUE == "fr" else en


def date_txt(d):
    return f"{d:%d/%m/%Y}" if LANGUE == "fr" else f"{d:%B} {d.day}, {d.year}"


def rang_txt(n):
    if LANGUE == "fr":
        return "1er" if n == 1 else f"{n}e"
    return f"{n}{ {1: 'st', 2: 'nd', 3: 'rd'}.get(n if n < 20 else n % 10, 'th') }"


def pct_txt(x):
    return f"{x * 100:.1f}".replace(".", ",") + " %" if LANGUE == "fr" else f"{x * 100:.1f}%"
TMP = Path(tempfile.mkdtemp())

# ------------------------------------------------------------------ polices (Windows, puis Linux)
CANDIDATS = [("C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/segoeuib.ttf"),
             ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"),
             ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")]
for reg, bold in CANDIDATS:
    if os.path.exists(reg) and os.path.exists(bold):
        pdfmetrics.registerFont(TTFont("Texte", reg)); pdfmetrics.registerFont(TTFont("Texte-Gras", bold))
        FONTE_PIL = bold
        break
else:
    sys.exit("Aucune police TrueType trouvée (Segoe UI, Arial ou DejaVu Sans).")

ENCRE, GRIS, BLEU = colors.HexColor("#1F1F24"), colors.HexColor("#6B6B76"), colors.HexColor("#1E63E9")
S = {
    "titre": ParagraphStyle("titre", fontName="Texte-Gras", fontSize=21, leading=26, textColor=ENCRE, spaceAfter=8),
    "h1": ParagraphStyle("h1", fontName="Texte-Gras", fontSize=14, leading=18, textColor=ENCRE, spaceBefore=10, spaceAfter=6),
    "h2": ParagraphStyle("h2", fontName="Texte-Gras", fontSize=11.5, leading=15, textColor=ENCRE, spaceBefore=6, spaceAfter=3),
    "corps": ParagraphStyle("corps", fontName="Texte", fontSize=10, leading=14.5, textColor=ENCRE, spaceAfter=6),
    "legende": ParagraphStyle("legende", fontName="Texte", fontSize=7.5, leading=10, textColor=GRIS, alignment=TA_CENTER, spaceAfter=8),
    "petit": ParagraphStyle("petit", fontName="Texte", fontSize=8, leading=11, textColor=GRIS),
    "cell": ParagraphStyle("cell", fontName="Texte", fontSize=8.5, leading=11.5, textColor=ENCRE),
    "cellg": ParagraphStyle("cellg", fontName="Texte-Gras", fontSize=8.5, leading=11.5, textColor=ENCRE),
}
LARGEUR = A4[0] - 40 * mm


def degrade(l, h):
    """Fond dégradé bleu nuit -> bleu QuickBite."""
    import numpy as np
    a, b = np.array([27, 31, 39]), np.array([122, 184, 217])
    t = (np.linspace(0, 1, l)[None, :] + np.linspace(0, 1, h)[:, None]) / 2
    return Image.fromarray((a + (b - a) * t[..., None]).astype("uint8"), "RGB")


def capture(nom, legende, titre_vide):
    """Capture posée sur un fond dégradé, ou cadre « à ajouter »."""
    l, h = 1600, 980
    fond = degrade(l, h)
    chemin = ECRANS / nom
    if chemin.exists():
        cap = Image.open(chemin).convert("RGB")
        cap.thumbnail((l - 140, h - 120))
        masque = Image.new("L", cap.size, 0)
        ImageDraw.Draw(masque).rounded_rectangle((0, 0, *cap.size), 18, fill=255)
        ombre = Image.new("RGBA", (cap.width + 30, cap.height + 30), (0, 0, 0, 0))
        ImageDraw.Draw(ombre).rounded_rectangle((15, 20, cap.width + 15, cap.height + 25), 22, fill=(40, 30, 90, 70))
        x, y = (l - cap.width) // 2, (h - cap.height) // 2
        fond.paste(ombre, (x - 15, y - 15), ombre)
        fond.paste(cap, (x, y), masque)
    else:
        d = ImageDraw.Draw(fond)
        d.rounded_rectangle((90, 70, l - 90, h - 70), 26, fill=(255, 255, 255), outline=(150, 140, 210), width=4)
        f1, f2 = ImageFont.truetype(FONTE_PIL, 46), ImageFont.truetype(FONTE_PIL, 30)
        d.text((l // 2, h // 2 - 40), titre_vide, font=f1, fill=(60, 60, 80), anchor="mm")
        d.text((l // 2, h // 2 + 30), L("Capture à ajouter : ", "Screenshot to add: ") + f"Ecrans/{nom}", font=f2, fill=(120, 120, 140), anchor="mm")
        d.text((l // 2, h // 2 + 75), L("puis relancez Docs/construire_documentation.py", "then run Docs/construire_documentation.py again"), font=f2, fill=(120, 120, 140), anchor="mm")
    p = TMP / f"cadre_{LANGUE}_{nom}"
    fond.save(p)
    return [RLImage(str(p), width=LARGEUR, height=LARGEUR * h / l), Paragraph(legende, S["legende"])]


def auteur():
    photo = IMAGES / "photo_auteur.png"
    cell_photo = RLImage(str(photo), width=11 * mm, height=11 * mm * 512 / 470) if photo.exists() else ""
    texte = Paragraph(f"<font name='Texte-Gras'>{AUTEUR}</font><br/><font color='#6B6B76' size='8'>{L("Data Analyst Business Intelligence", "Business Intelligence Data Analyst")}</font>", S["corps"])
    t = Table([[cell_photo, texte]], colWidths=[14 * mm, LARGEUR - 14 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    return t


def tableau(lignes, largeurs):
    data = [[Paragraph(c, S["cellg"] if i == 0 else S["cell"]) for c in l] for i, l in enumerate(lignes)]
    t = Table(data, colWidths=[LARGEUR * w for w in largeurs], repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E6F1F8")),
                           ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor("#C7DDEA")),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 4),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    return t


def chiffres():
    try:
        import pandas as pd
        x = PROJET / "Data Source" / "Donnees_concurrence.xlsx"
        o = pd.read_excel(x, sheet_name="company_operations"); m = pd.read_excel(x, sheet_name="market_share")
        part = m.sort_values("week_date").groupby("company").market_share.last()
        return dict(debut=pd.to_datetime(o.real_date).min(), fin=pd.to_datetime(o.real_date).max(),
                    part_qb=part.get("QuickBite"), rang=int(part.rank(ascending=False)["QuickBite"]))
    except Exception:
        return None


def separateur():
    t = Table([[""]], colWidths=[LARGEUR], rowHeights=[2])
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.5, colors.HexColor("#C7DDEA"))]))
    return t


def pied(c, doc):
    c.saveState(); c.setFont("Texte", 7.5); c.setFillColor(GRIS)
    c.drawString(20 * mm, 12 * mm, L("QuickBite · analyse concurrentielle · Tableau · documentation",
                                     "QuickBite · competitor analysis · Tableau · documentation"))
    c.drawRightString(A4[0] - 20 * mm, 12 * mm, f"{doc.page}")
    c.restoreState()


GROUPES = (
    ("01_operations.png", ("Opérations", "Operations"),
     ("Commandes par jour, restaurants partenaires, livreurs actifs, délai de livraison et note clients. La part de "
      "marché de chaque entreprise accompagne les cartes.",
      "Orders per day, partner restaurants, active drivers, delivery time and customer rating. Each company's market "
      "share sits alongside the cards.")),
    ("02_prix.png", ("Prix", "Pricing"),
     ("Panier moyen, frais de livraison et de service, majoration aux heures de pointe et remises. Les guerres des prix "
      "apparaissent nettement : frais en chute pendant deux semaines, commandes en hausse.",
      "Average order value, delivery and service fees, surge pricing and discounts. Price wars stand out clearly: fees "
      "drop for two weeks while orders rise.")),
    ("03_reseaux_sociaux.png", ("Réseaux sociaux", "Social media"),
     ("Part de voix, abonnés et engagement sur Instagram, TikTok et X, et sentiment global. Une polémique se lit par "
      "un pic de mentions et un sentiment en baisse.",
      "Share of voice, followers and engagement on Instagram, TikTok and X, and overall sentiment. A controversy shows "
      "up as a spike in mentions and a drop in sentiment.")),
    ("04_application.png", ("Application", "App"),
     ("Installations totales et quotidiennes, classement et note sur l'App Store, avis par jour. Les campagnes "
      "marketing font bondir les téléchargements, et le classement suit.",
      "Total and daily installs, App Store ranking and rating, reviews per day. Marketing campaigns make downloads "
      "jump, and the ranking follows.")),
    ("05_actualites.png", ("Actualités", "News"),
     ("Les événements récents de chaque entreprise : partenariats, lancements, levées de fonds, pannes… Chacun a un "
      "impact chiffré et un effet visible sur les indicateurs.",
      "Recent events for each company: partnerships, launches, funding rounds, outages… Each has an impact score and a "
      "visible effect on the metrics.")),
)


def construire(ch):
    sortie = ICI / f"Documentation_Analyse_concurrentielle_{LANGUE.upper()}.pdf"
    st = []
    st += capture("00_couverture.png", L("Réalisé avec Tableau", "Built with Tableau"),
                  L("Analyse concurrentielle dynamique", "Dynamic competitor analysis"))
    st.append(Paragraph(L("QuickBite face à ses concurrents : un tableau de bord d'analyse concurrentielle piloté par paramètres",
                          "QuickBite versus its competitors: a parameter-driven competitor analysis dashboard"), S["titre"]))
    st += [auteur(), Paragraph(date_txt(dt.date.today()), S["petit"]), Spacer(1, 6)]
    st.append(Paragraph(L(
        "QuickBite, service fictif de livraison de repas, veut savoir où il se situe face à ses quatre principaux "
        "concurrents (Delivio, Urbeat, Gourmio et Platéo, eux aussi fictifs). Ce tableau de bord Tableau compare chaque "
        "jour une vingtaine d'indicateurs répartis en quatre groupes (opérations, prix, réseaux sociaux, application) "
        "sur une période au choix, et signale les actualités qui expliquent les variations.",
        "QuickBite, a fictional meal delivery service, wants to know where it stands against its four main competitors "
        "(Delivio, Urbeat, Gourmio and Platéo, also fictional). Every day, this Tableau dashboard compares some twenty "
        "metrics in four groups (operations, pricing, social media, app) over a period of your choice, and flags the "
        "news that explains the changes. The dashboard itself is in French; this document explains it in English."),
        S["corps"]))
    if ch:
        st.append(Paragraph(L(
            f"Données simulées du {date_txt(ch['debut'])} au {date_txt(ch['fin'])} · part de marché de QuickBite : "
            f"{pct_txt(ch['part_qb'])} ({rang_txt(ch['rang'])} du marché).",
            f"Simulated data from {date_txt(ch['debut'])} to {date_txt(ch['fin'])} · QuickBite market share: "
            f"{pct_txt(ch['part_qb'])} ({rang_txt(ch['rang'])} in the market)."), S["petit"]))
    st += [separateur(), Paragraph(L("Utiliser le tableau de bord", "Using the dashboard"), S["h1"]), Paragraph(L(
        "Dans la barre de gauche, choisissez un <b>groupe d'indicateurs</b> et une <b>période d'analyse</b> (1 semaine, "
        "1 mois, 2 mois ou 3 mois). Le bandeau du haut affiche les valeurs de référence de QuickBite. Les quatre cartes "
        "comparent QuickBite à chaque concurrent : un point vert signale que QuickBite fait mieux, un point rouge qu'il "
        "fait moins bien. Les valeurs des cartes sont des moyennes sur toute la période choisie, comme les courbes, qui "
        "montrent l'évolution quotidienne. Cliquez sur un indicateur pour voir toute la période, ouvrez "
        "<b>Actualités</b> pour lire les événements récents, et utilisez <b>Exporter</b> pour obtenir une image ou un PDF.",
        "In the left-hand bar, choose a <b>metric group</b> (<i>Opérations, Prix, Réseaux sociaux, Application</i>) and an "
        "<b>analysis period</b> (<i>1 semaine</i> = 1 week, <i>1 mois</i> = 1 month, <i>2 mois</i>, <i>3 mois</i>). The top "
        "banner shows QuickBite's baseline values. The four cards compare QuickBite with each competitor: a green dot "
        "means QuickBite does better, a red dot that it does worse. Card values are averages over the whole selected "
        "period, like the curves, which show the daily trend. Click a metric to see the full period, open "
        "<b>Actualités</b> (news) to read recent events, and use <b>Exporter</b> (export) to get an image or a PDF."),
        S["corps"])]
    for nom, titre, texte in GROUPES:
        titre_l, texte_l = L(*titre), L(*texte)
        st += [PageBreak(), Paragraph(titre_l if LANGUE == "fr" else f"{titre_l} (<i>{titre[0]}</i>)", S["h1"])]
        st += capture(nom, L(f"Groupe « {titre[0]} »", f"Group \"{titre[0]}\""), titre_l)
        st.append(Paragraph(texte_l, S["corps"]))

    st += [PageBreak(), Paragraph(L("Données et mise à jour", "Data and refresh"), S["h1"]), Paragraph(L(
        "Le notebook <b>Code/Mise_a_jour_donnees_Concurrence.ipynb</b> génère les 8 tables du classeur Excel sur une "
        "fenêtre glissante de 91 jours. Le générateur est stable : chaque jour a sa propre graine, et le passé ne change "
        "pas d'une exécution à l'autre. Quatorze contrôles bloquent l'écriture en cas d'incohérence : parts de marché et "
        "parts de voix à 100 %, installations jamais en baisse, classement cohérent avec les téléchargements, etc.",
        "The notebook <b>Code/Mise_a_jour_donnees_Concurrence.ipynb</b> generates the 8 tables of the Excel workbook over "
        "a rolling 91-day window. The generator is stable: each day has its own seed, so the past does not change from "
        "one run to the next. Fourteen checks block the write if anything is inconsistent: market shares and shares of "
        "voice summing to 100%, installs never decreasing, ranking consistent with downloads, etc."),
        S["corps"]), tableau(L([
        ["Étape", "Outil", "Rôle"],
        ["1. Planification", "Planificateur de tâches Windows", "lance <b>cron_concurrence.bat</b> chaque jour à 00:45"],
        ["2. Données", "run_notebook.py + notebook", "génère la veille, contrôle, sauvegarde, écrit Excel et CSV"],
        ["3. Classeurs", "actualiser_twbx.py (Hyper API)", "met à jour l'extrait et la période dans les deux .twbx"],
        ["4. Copie", "robocopy", "copie Data Source dans OneDrive\\Fichier_Tableau\\&lt;projet&gt;"],
        ["5. Publication", "Tableau Desktop Public Edition", "Serveur > Tableau Public > Enregistrer"],
    ], [
        ["Step", "Tool", "Role"],
        ["1. Scheduling", "Windows Task Scheduler", "runs <b>cron_concurrence.bat</b> every day at 00:45"],
        ["2. Data", "run_notebook.py + notebook", "generates the previous day, checks, backs up, writes Excel and CSV"],
        ["3. Workbooks", "actualiser_twbx.py (Hyper API)", "updates the extract and the period label in both .twbx files"],
        ["4. Copy", "robocopy", "copies Data Source to OneDrive\\Fichier_Tableau\\&lt;project&gt;"],
        ["5. Publishing", "Tableau Desktop Public Edition", "Server > Tableau Public > Save"],
    ]), [0.2, 0.32, 0.48])]
    st += [Paragraph(L("Ce qui a changé par rapport à l'original", "What changed from the original"), S["h1"]), Paragraph(L(
        "Les concurrents d'origine étaient des entreprises réelles, présentées avec des chiffres et des actualités "
        "inventés. Ils sont remplacés par des noms fictifs. Les données sont rendues cohérentes : parts de marché et "
        "parts de voix à 100 %, installations cumulées, classement fondé sur les téléchargements, une seule colonne de "
        "date. Le classeur est entièrement traduit, l'image de fond redessinée en français, et la période se met à jour "
        "à chaque exécution.",
        "The original competitors were real companies, shown with invented figures and news. They are replaced with "
        "fictional names. The data is made consistent: market shares and shares of voice summing to 100%, cumulative "
        "installs, ranking based on downloads, a single date column. The workbook is fully translated into French, the "
        "background image redrawn in French, and the period label updates on every run."), S["corps"]),
        Paragraph(L("Correction des moyennes par période", "Period averages fixed"), S["h2"]), Paragraph(L(
        "Dans le classeur d'origine, les cartes de comparaison ne moyennaient qu'une tranche de la période : avec "
        "« 2 mois », seulement les jours 31 à 60, alors que les courbes et le texte « sur les derniers 2 mois » portaient "
        "sur les 60 derniers jours. Les 72 champs concernés utilisent maintenant la même fenêtre cumulée que les courbes "
        "(script <b>Code/corriger_moyennes_periode.py</b>). Exemple (données au 4 déc. 2026) : commandes/jour de QuickBite sur 2 mois, 109 072 au "
        "lieu de 106 994.",
        "In the original workbook, the comparison cards only averaged one slice of the period: with \"2 months\", only "
        "days 31 to 60, whereas the curves and the \"over the last 2 months\" label covered the last 60 days. The 72 "
        "affected fields now use the same cumulative window as the curves (script "
        "<b>Code/corriger_moyennes_periode.py</b>). Example (data as of Dec 4, 2026): QuickBite orders per day over 2 months, 109,072 instead of "
        "106,994."), S["corps"]),
        Paragraph(L("Crédits", "Credits"), S["h2"]), Paragraph(L(
        "Design original : Stephanie N. Anyama (« Dynamic Competitor Analysis Dashboard », Tableau Public). "
        "Adaptation, traduction, données simulées et automatisation : Moise Hounmenou. Toutes les entreprises et "
        "toutes les données sont fictives.",
        "Original design: Stephanie N. Anyama (\"Dynamic Competitor Analysis Dashboard\", Tableau Public). Adaptation, "
        "French translation, simulated data and automation: Moise Hounmenou. All companies and all data are fictional."),
        S["corps"])]

    doc = SimpleDocTemplate(str(sortie), pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=18 * mm,
                            bottomMargin=20 * mm, author=AUTEUR,
                            title=L("Analyse concurrentielle dynamique — Documentation",
                                    "Dynamic Competitor Analysis — Documentation"))
    doc.build(st, onFirstPage=pied, onLaterPages=pied)
    print(f"PDF écrit : {sortie}")


if __name__ == "__main__":
    langues = [a.lower() for a in sys.argv[1:]] or ["fr", "en"]
    if not set(langues) <= {"fr", "en"}:
        sys.exit("Langues possibles : fr, en")
    donnees = chiffres()
    for LANGUE in langues:
        construire(donnees)
