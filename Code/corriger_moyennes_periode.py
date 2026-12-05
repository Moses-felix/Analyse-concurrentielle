"""
Corrige les moyennes par période des cartes de comparaison (classeur d'origine).

Problème : les champs « … (O) », « … (P) », « … (A) », « … (S) » faisaient
    AVG(IF [Période] = [Time Period Column] THEN … END)
Or [Time Period Column] range chaque jour dans UNE tranche exclusive (≤ 7 j, 8–30 j, 31–60 j, 61–90 j).
Avec « 2 mois », les cartes moyennaient donc seulement les jours 31 à 60, alors que les courbes
et le texte « sur les derniers 2 mois » portent sur les 60 derniers jours.

Correction : la condition devient une fenêtre cumulée, identique à celle des courbes :
    [date] >= dernier jour − 0 / 7 / 30 / 60 / 90 jours selon la période.
[Time Period Column] reste inchangé : il construit le menu des périodes et sa mise en surbrillance.

Usage (depuis Code, Tableau fermé) :
  python corriger_moyennes_periode.py "..\\Analyse_concurrentielle_FR.twbx" ["..\\…_presentation_1592x1080.twbx"]
Le script ne fait rien sur un classeur déjà corrigé. Une copie est gardée dans Data Source/Sauvegardes.
"""
import datetime as dt
import os
import re
import shutil
import sys
import zipfile

ANCIEN = "[Parameters].[Parameter 2] = [Calculation_911978926844403724]"
NOUVEAU = ("DATETRUNC('day', [date]) >= DATEADD('day', CASE [Parameters].[Parameter 2] "
           "WHEN '1 jour' THEN 0 WHEN '1 semaine' THEN -7 WHEN '1 mois' THEN -30 WHEN '2 mois' THEN -60 "
           "ELSE -90 END, DATETRUNC('day', { MAX([date])}))")


def corriger_xml(xml):
    """Remplacement dans le texte brut, avec l'échappement du fichier (attributs entre ' ou entre ")."""
    apostrophe = "&apos;" if "formula='" in xml else "'"
    nouveau = NOUVEAU.replace(">", "&gt;").replace("'", apostrophe)
    n = xml.count(ANCIEN)
    return xml.replace(ANCIEN, nouveau), n


def main(twbx):
    with zipfile.ZipFile(twbx) as z:
        membres = {i.filename: (i, z.read(i)) for i in z.infolist()}
    twb = next(m for m in membres if m.endswith(".twb"))
    xml, n = corriger_xml(membres[twb][1].decode("utf-8"))
    if n == 0:
        print(f"[OK] {os.path.basename(twbx)} : déjà corrigé")
        return
    sauvegardes = os.path.join(os.path.dirname(os.path.abspath(twbx)), "Data Source", "Sauvegardes")
    os.makedirs(sauvegardes, exist_ok=True)
    base = os.path.splitext(os.path.basename(twbx))[0]
    shutil.copy2(twbx, os.path.join(sauvegardes, f"{base}_avant_correction_periodes_{dt.datetime.now():%Y%m%d_%H%M%S}.twbx"))
    nouveau = twbx + ".nouveau"
    with zipfile.ZipFile(nouveau, "w", zipfile.ZIP_DEFLATED) as z:
        for nom, (info, data) in membres.items():
            z.writestr(info, xml.encode("utf-8") if nom == twb else data, zipfile.ZIP_DEFLATED)
    os.replace(nouveau, twbx)
    print(f"[OK] {os.path.basename(twbx)} : {n} formules corrigées")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    try:
        for f in sys.argv[1:]:
            main(f)
    except PermissionError:
        print("[ÉCHEC] Un classeur est ouvert dans Tableau : fermez-le puis relancez."); sys.exit(1)
