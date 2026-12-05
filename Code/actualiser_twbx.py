"""
Met à jour l'extrait de données DANS le classeur Tableau packagé (.twbx) à partir de
Data Source/Donnees_concurrence.xlsx (8 feuilles), sans ouvrir Tableau, ainsi que le texte de période
affiché à droite du titre. Il reste ensuite à republier sur Tableau Public.

Usage :
  python actualiser_twbx.py "<classeur.twbx>" "<Donnees_concurrence.xlsx>"

- Ne fait rien si le classeur est déjà plus récent que le fichier Excel.
- Fermez le classeur dans Tableau avant de lancer le script.
- Une copie de l'ancien .twbx est gardée dans Data Source/Sauvegardes (3 copies au plus).
- Nécessite : pip install tableauhyperapi pandas openpyxl
Code de sortie : 0 = OK ou déjà à jour, 1 = erreur.
"""
import datetime as dt
import math
import os
import re
import shutil
import sys
import tempfile
import zipfile

import pandas as pd
from tableauhyperapi import HyperProcess, Telemetry, Connection, Inserter

MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
MOTIF_PERIODE = re.compile(r"Données simulées · [^<]*")


def conv(v, typ):
    if v is None or v is pd.NaT or (isinstance(v, float) and math.isnan(v)):
        return None
    s = str(typ)
    if s.startswith(("BIG_INT", "INT", "SMALL_INT")): return int(v)
    if s.startswith("DOUBLE"): return float(v)
    if s.startswith("TIMESTAMP"): return pd.Timestamp(v).to_pydatetime()
    if s.startswith("DATE"): return pd.Timestamp(v).date()
    return str(v)


def main(twbx, excel):
    if os.path.getmtime(twbx) > os.path.getmtime(excel):
        print("[OK] classeur déjà à jour (plus récent que le fichier Excel)")
        return
    feuilles = pd.read_excel(excel, sheet_name=None)
    tmpdir = tempfile.mkdtemp()
    with zipfile.ZipFile(twbx) as z:
        z.extractall(tmpdir); membres = z.namelist()
    maj = 0
    with HyperProcess(Telemetry.DO_NOT_SEND_USAGE_DATA_TO_TABLEAU) as hp:
        for m in [m for m in membres if m.startswith("Data/") and m.lower().endswith((".hyper", ".tmp"))]:
            try:
                conn = Connection(hp.endpoint, os.path.join(tmpdir, m))
            except Exception:
                continue
            with conn as c:
                for schema in c.catalog.get_schema_names():
                    for t in c.catalog.get_table_names(schema):
                        feuille = t.name.unescaped.rsplit("_", 1)[0].replace("!", "_")   # brand!health_0E4D… -> brand_health
                        if feuille not in feuilles:
                            continue
                        df, d = feuilles[feuille], c.catalog.get_table_definition(t)
                        cols = [x.name.unescaped for x in d.columns]
                        manque = set(cols) - set(df.columns)
                        if manque:
                            raise ValueError(f"Colonnes absentes de la feuille {feuille} : {sorted(manque)}")
                        c.execute_command(f"DELETE FROM {t}")
                        with Inserter(c, d) as ins:
                            ins.add_rows([conv(r[n], x.type) for n, x in zip(cols, d.columns)]
                                         for r in df[cols].astype(object).to_dict("records"))
                            ins.execute()
                        print(f"[extrait] {feuille:20} {len(df):>6} lignes")
                        maj += 1
    if maj == 0:
        raise RuntimeError("Aucune table d'extrait reconnue dans le classeur.")
    jours = pd.to_datetime(feuilles["company_operations"].real_date)
    fin = jours.max()
    periode = f"Données simulées · {jours.dt.normalize().nunique()} jours au {fin.day} {MOIS[fin.month - 1]} {fin.year}"
    for m in [m for m in membres if m.endswith(".twb")]:
        chemin = os.path.join(tmpdir, m)
        with open(chemin, encoding="utf-8") as f:
            xml = f.read()
        xml, n = MOTIF_PERIODE.subn(periode, xml)
        with open(chemin, "w", encoding="utf-8") as f:
            f.write(xml)
        print(f"[texte] « {periode} »" + ("" if n else " (texte introuvable)"))
    sauvegardes = os.path.join(os.path.dirname(os.path.abspath(excel)), "Sauvegardes")
    os.makedirs(sauvegardes, exist_ok=True)
    base = os.path.splitext(os.path.basename(twbx))[0]
    shutil.copy2(twbx, os.path.join(sauvegardes, f"{base}_{dt.datetime.now():%Y%m%d_%H%M%S}.twbx"))
    for vieux in sorted(f for f in os.listdir(sauvegardes) if f.startswith(base + "_2") and f.endswith(".twbx"))[:-3]:
        os.remove(os.path.join(sauvegardes, vieux))
    nouveau = twbx + ".nouveau"
    with zipfile.ZipFile(nouveau, "w", zipfile.ZIP_DEFLATED) as z:
        for m in membres:
            z.write(os.path.join(tmpdir, m), m)
    os.replace(nouveau, twbx)
    shutil.rmtree(tmpdir, ignore_errors=True)
    print(f"[OK] extrait mis à jour dans {twbx}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    try:
        main(sys.argv[1], sys.argv[2])
    except PermissionError:
        print("[ÉCHEC] Le classeur est ouvert dans Tableau : fermez-le puis relancez."); sys.exit(1)
    except Exception as e:
        print(f"[ÉCHEC] {e}"); sys.exit(1)
