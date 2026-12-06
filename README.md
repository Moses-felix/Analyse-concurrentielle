# Analyse concurrentielle dynamique — QuickBite (Tableau, en français)

*English version: [README2.md](README2.md)*

**Dashboard en ligne : [Tableau Public](https://public.tableau.com/views/Analyse_concurrentielle_FR/Analyseconcurrentielle)**

**Question** : où QuickBite, service de livraison de repas, se situe-t-il face à ses quatre concurrents, et qu'est-ce qui explique les écarts ?

Le tableau de bord Tableau est piloté par paramètres :
- un groupe d'indicateurs : opérations, prix, réseaux sociaux, application ;
- une période : 1 semaine, 1 mois, 2 mois ou 3 mois ;
- des comparaisons indicateur par indicateur avec chaque concurrent ;
- un fil d'actualités.

Les données sont **simulées** et **cohérentes**. Elles sont mises à jour chaque jour par une tâche planifiée, avec une copie OneDrive.

> Design original : **Stephanie N. Anyama** (*Dynamic Competitor Analysis Dashboard*, Tableau Public).
> Adaptation, traduction, données et automatisation : **Moise Hounmenou**.
> **Toutes les entreprises sont fictives** : QuickBite, Delivio, Urbeat, Gourmio, Platéo.

## 1. Démarrer
1. Décompressez le dossier dans `D:\A_PROJET\Terminé\Tableaux\Analyse_concurrentielle_dashboard\`.
2. Ouvrez **`Analyse_concurrentielle_FR.twbx`** dans Tableau Desktop **Public Edition** : les données sont incluses.
3. Pour régénérer les données : ouvrez `Code\Mise_a_jour_donnees_Concurrence.ipynb` et faites *Exécuter tout*. Lancez ensuite :
   `python actualiser_twbx.py "..\Analyse_concurrentielle_FR.twbx" "..\Data Source\Donnees_concurrence.xlsx"`

## 2. Contenu
```
Analyse_concurrentielle_dashboard/
├── Analyse_concurrentielle_FR.twbx                      ← 1400 × 950 : à publier sur Tableau Public
├── Analyse_concurrentielle_FR_presentation_1592x1080.twbx ← mode présentation (F7) sur écran Full HD
├── README.md · README2.md                      ← ce fichier (FR) et sa version anglaise
├── Code/
│   ├── Mise_a_jour_donnees_Concurrence.ipynb ← génération → contrôles → sauvegarde → Excel + CSV → résumé
│   ├── concurrence.py                        ← générateur stable (8 tables) et 14 contrôles
│   ├── run_notebook.py · actualiser_twbx.py
│   ├── corriger_moyennes_periode.py          ← correctif des moyennes par période (déjà appliqué)
│   ├── cron_concurrence.bat · installer_tache_planifiee.bat · requirements.txt
├── Data Source/   ← Donnees_concurrence.xlsx (8 feuilles), csv/, Sauvegardes/
├── Docs/          ← Documentation PDF FR et EN (+ script), dictionnaire, choix et corrections, guide de publication
│                    (versions anglaises : data_dictionary.md, design_choices_and_fixes.md, publishing_guide.md)
├── Ecrans/ · Images/ · Portfolio/ · Automatisation/
```

## 3. Mise à jour automatique
1. Installez les dépendances une fois : `D:\A_PROJET\.venv\Scripts\python.exe -m pip install -r Code\requirements.txt`.
2. Dans `Code\cron_concurrence.bat`, vérifiez la partie **A ADAPTER** : chemin du venv et `Fichier_Tableau`.
3. Testez avec `cron_concurrence.bat --simulation`, puis lisez `Code\log_concurrence.txt`.
4. Lancez `installer_tache_planifiee.bat`. La tâche « Tableau - Concurrence » tournera chaque jour à 00:45 et enchaînera trois étapes :
   - ajout de la veille aux données ;
   - mise à jour des deux `.twbx`, y compris le texte « Données simulées · 91 jours au … » ;
   - copie vers `%OneDrive%\Fichier_Tableau\Analyse_concurrentielle_dashboard\Data Source`.

Il reste à republier sur Tableau Public. Pour éviter cette étape, utilisez l'option Google Sheets décrite dans `Docs/guide_publication.md`.

## 4. Points d'attention
- **Fermez le classeur dans Tableau** pendant la mise à jour, sinon l'extrait n'est pas réécrit (c'est indiqué dans le journal).
- **Changer la graine.** Avec une autre `GRAINE` dans le notebook, vous obtenez un autre historique, toujours cohérent.
- **Ce qui a été corrigé** par rapport à l'original est détaillé dans `Docs/choix_et_corrections.md`.
- **Deux classeurs.** Une modification faite dans Tableau sur le classeur 1400 × 950 doit aussi être faite sur le classeur 1592 × 1080. Si vous repartez d'un ancien classeur, relancez `python corriger_moyennes_periode.py "..\<classeur>.twbx"` : le script ne fait rien sur un classeur déjà corrigé.
- **Documentation** : déposez vos captures dans `Ecrans/`, puis lancez `python Docs\construire_documentation.py`, qui produit le PDF français et le PDF anglais.
