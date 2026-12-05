# Analyse concurrentielle dynamique — Tableau

*English version: [project_description_EN.md](project_description_EN.md)*

## Texte court (carte du portfolio)
QuickBite face à 4 concurrents : une vingtaine d'indicateurs, 4 périodes, actualités. Tableau piloté par paramètres, données Python cohérentes et mises à jour chaque jour.

## Texte long
**Question métier.** Où QuickBite, service de livraison de repas (fictif), se situe-t-il face à ses quatre concurrents, et qu'est-ce qui explique les écarts ?

**Ce que j'ai fait.**
- **Adaptation d'un dashboard Tableau avancé**, design original de Stephanie N. Anyama : 134 feuilles, zones affichées ou masquées selon des paramètres, sélecteurs de groupe d'indicateurs et de période.
- **Intégrité des données** :
  - les entreprises réelles, présentées avec des chiffres inventés, ont été remplacées par des concurrents fictifs ;
  - parts de marché et parts de voix corrigées à 100 % ;
  - installations cumulées, classement App Store cohérent avec les téléchargements.
- **Générateur Python stable** : 8 tables reliées sur une fenêtre glissante de 91 jours, avec 14 contrôles bloquants. Chaque actualité a un effet visible sur les indicateurs.
- **Correction d'un défaut du classeur d'origine** : les cartes de comparaison ne moyennaient qu'une tranche de la période choisie (jours 31 à 60 pour « 2 mois »). 72 champs passent sur la même fenêtre cumulée que les courbes.
- **Traduction complète** en français, y compris l'image de fond, redessinée en Python.
- **Automatisation** :
  - une tâche Windows quotidienne met à jour l'Excel, les extraits des deux classeurs (API Hyper) et la copie OneDrive ;
  - en option, GitHub Actions et Google Sheets assurent la mise à jour en ligne.
- **Documentation** en français et en anglais (PDF et Markdown).

**Outils.** Tableau Desktop Public Edition (paramètres, zones dynamiques, LOD), Python (pandas, numpy, Pillow, Tableau Hyper API, ReportLab), Planificateur de tâches Windows, OneDrive, GitHub Actions.

## Questions d'entretien à préparer
1. Comment fonctionne l'affichage dynamique des zones selon les paramètres ?
2. Pourquoi avez-vous remplacé les noms d'entreprises réelles ?
3. Comment garantissez-vous que le passé ne change pas quand les données sont régénérées ?
4. Comment lire la part de voix et la relier au sentiment ?
5. Comment avez-vous repéré que les cartes et les courbes ne portaient pas sur la même période ?
