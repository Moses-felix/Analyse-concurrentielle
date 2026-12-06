# Dynamic competitor analysis — QuickBite (Tableau, French-language dashboard)

*Version française : [README.md](README.md)*

**Live dashboard: [Tableau Public](https://public.tableau.com/views/Analyse_concurrentielle_FR/Analyseconcurrentielle)**

**Business question**: where does QuickBite, a meal delivery service, stand against its four competitors, and what explains the gaps?

The Tableau dashboard is driven by parameters:
- a metric group: operations, pricing, social media, app;
- a period: 1 week, 1 month, 2 months or 3 months;
- metric-by-metric comparisons with each competitor;
- a news feed.

The data is **simulated** and **consistent**. A scheduled task updates it every day and copies it to OneDrive.

The dashboard itself is in French. The English PDF (`Docs/Documentation_Analyse_concurrentielle_EN.pdf`) explains it and translates the labels.

> Original design: **Stephanie N. Anyama** (*Dynamic Competitor Analysis Dashboard*, Tableau Public).
> Adaptation, French translation, data and automation: **Moise Hounmenou**.
> **All companies are fictional**: QuickBite, Delivio, Urbeat, Gourmio, Platéo.

## 1. Getting started
1. Unzip the folder into `D:\A_PROJET\Terminé\Tableaux\Analyse_concurrentielle_dashboard\`.
2. Open **`Analyse_concurrentielle_FR.twbx`** in Tableau Desktop **Public Edition**: the data is included.
3. To regenerate the data, open `Code\Mise_a_jour_donnees_Concurrence.ipynb` and choose *Run All*. Then run, from `Code`:
   `python actualiser_twbx.py "..\Analyse_concurrentielle_FR.twbx" "..\Data Source\Donnees_concurrence.xlsx"`

## 2. Contents
```
Analyse_concurrentielle_dashboard/
├── Analyse_concurrentielle_FR.twbx                      ← 1400 × 950: publish this one on Tableau Public
├── Analyse_concurrentielle_FR_presentation_1592x1080.twbx ← presentation mode (F7) on a Full HD screen
├── README.md · README2.md                               ← French and English readme
├── Code/
│   ├── Mise_a_jour_donnees_Concurrence.ipynb ← generation → checks → backup → Excel + CSV → summary
│   ├── concurrence.py                        ← stable generator (8 tables) and 14 checks
│   ├── run_notebook.py · actualiser_twbx.py
│   ├── corriger_moyennes_periode.py          ← period-average fix (already applied)
│   ├── cron_concurrence.bat · installer_tache_planifiee.bat · requirements.txt
├── Data Source/   ← Donnees_concurrence.xlsx (8 sheets), csv/, Sauvegardes/ (backups)
├── Docs/          ← French and English PDF documentation (+ script), data dictionary, design choices, publishing guide
│                    (English versions: data_dictionary.md, design_choices_and_fixes.md, publishing_guide.md)
├── Ecrans/ (screenshots) · Images/ · Portfolio/ · Automatisation/
```

## 3. Automatic refresh
1. Install the dependencies once: `D:\A_PROJET\.venv\Scripts\python.exe -m pip install -r Code\requirements.txt`.
2. In `Code\cron_concurrence.bat`, check the **A ADAPTER** ("to adapt") section: venv path and `Fichier_Tableau`.
3. Dry run with `cron_concurrence.bat --simulation`, then read `Code\log_concurrence.txt`.
4. Run `installer_tache_planifiee.bat`. The "Tableau - Concurrence" task runs every day at 00:45 and chains three steps:
   - adds the previous day to the data;
   - updates both `.twbx` files, including the label "Données simulées · 91 jours au …" (simulated data · 91 days to …);
   - copies to `%OneDrive%\Fichier_Tableau\Analyse_concurrentielle_dashboard\Data Source`.

You still need to republish to Tableau Public. To skip that step, use the Google Sheets option described in `Docs/publishing_guide.md`.

## 4. Things to watch
- **Close the workbook in Tableau** during the refresh, or the extract is not rewritten (the log says so).
- **Changing the seed.** A different `GRAINE` in the notebook gives a different history, still consistent.
- **What was fixed** compared with the original is detailed in `Docs/design_choices_and_fixes.md`, including the period averages: the comparison cards now average the whole selected period, like the curves.
- **Two workbooks.** A change made in Tableau to the 1400 × 950 workbook must also be made to the 1592 × 1080 one. If you start again from an old workbook, run `python corriger_moyennes_periode.py "..\<workbook>.twbx"`; the script does nothing on a workbook that is already fixed.
- **Documentation**: put your screenshots in `Ecrans/`, then run `python Docs\construire_documentation.py`, which builds the French and English PDFs.
