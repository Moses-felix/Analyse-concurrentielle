# Choix et corrections par rapport au classeur d'origine

*English version: [design_choices_and_fixes.md](design_choices_and_fixes.md)*

Classeur d'origine : *Dynamic Competitor Analysis Dashboard*, de Stephanie N. Anyama (Tableau Public, profil neto.anyama), sur les données du 3e trimestre 2025.

## 1. Concurrents fictifs
Le classeur d'origine attribuait des chiffres inventés à des entreprises réelles de la livraison de repas : parts de marché, notes, recrutements… Il leur attribuait aussi des « actualités », dont un procès et des rumeurs de rachat.

Publier ces données dans un portfolio pourrait induire en erreur, voire nuire à ces entreprises. Les quatre concurrents s'appellent donc désormais **Delivio, Urbeat, Gourmio et Platéo**, tous fictifs, comme QuickBite. Le renommage s'applique aux données, aux paramètres, aux formules et aux noms de feuilles. Le tableau de bord indique aussi « Données simulées ».

## 2. Données cohérentes
| Problème dans les données d'origine | Correction |
|---|---|
| Part de voix quotidienne totale entre 104 % et 130 % | part des mentions du jour : 100 % exactement |
| Part de marché sans lien avec les commandes (QuickBite à 2 % avec autant de commandes que ses concurrents) | part des commandes de la semaine : 100 % exactement |
| « Installations totales » qui baissent d'un jour à l'autre | cumul des téléchargements : jamais en baisse |
| Classement App Store tiré au hasard (1 à 24), sans lien avec les téléchargements | classement fondé sur les téléchargements, rangs distincts |
| Offres d'emploi ≠ livreurs + tech + opérations (écarts d'arrondi) | somme exacte |
| Colonnes `date` et `real_date` décalées de 33 jours, utilisées tour à tour par les calculs | une seule date (les deux colonnes sont identiques) |
| Actualités sans effet sur les indicateurs | chaque actualité modifie les indicateurs concernés : pic de téléchargements, baisse des frais, hausse des mentions… |
| Données figées sur juillet–septembre 2025 | fenêtre glissante des 91 derniers jours, mise à jour chaque jour |

## 3. Français
- **Textes** : tout ce qui est visible est traduit (titres, info-bulles, instructions).
- **Valeurs** : les groupes d'indicateurs (Opérations, Prix, Réseaux sociaux, Application, Actualités), les périodes (1 jour … 3 mois) et les noms d'indicateurs sont traduits partout de la même façon, dans les paramètres, les formules et les filtres.
- **Classement** : 1er, 2e… au lieu de 1st, 2nd…
- **Image de fond** : redessinée en français. L'originale est conservée dans `Images/Fond_original_EN.png`.
- **Période** : « Q3 2025 » est remplacé par un texte réécrit à chaque mise à jour (« Données simulées · 91 jours au … »).

## 4. Crédits
« Adapté par Moise Hounmenou », avec la photo, qui renvoie vers le portfolio, et « Design : Stephanie N. Anyama » dans la barre latérale.

## 5. Deux tailles
- 1400 × 950 pour Tableau Public.
- 1592 × 1080 pour le mode présentation sur un écran Full HD : même format, objets et polices agrandis × 1,137.

## 6. Moyennes par période (décembre 2026)
Dans le classeur d'origine, les cartes de comparaison (bandeau QuickBite et cartes des quatre concurrents) faisaient `AVG(IF [Période] = [Time Period Column] …)`. Or `Time Period Column` range chaque jour dans **une seule** tranche : 0–7 jours, 8–30, 31–60, 61–90. Résultat :

| Période choisie | Jours réellement moyennés avant | Après |
|---|---|---|
| 1 semaine | 7 derniers jours | 7 derniers jours |
| 1 mois | jours 8 à 30 (sans la dernière semaine) | 30 derniers jours |
| 2 mois (par défaut) | jours 31 à 60 | 60 derniers jours |
| 3 mois | jours 61 à 90 | 90 derniers jours |

Les courbes et le texte « sur les derniers … » portaient, eux, sur la fenêtre cumulée : les cartes et les courbes ne décrivaient pas la même période. Exemple au 4 déc. 2026 : commandes/jour de QuickBite sur 2 mois, 106 994 avant, 109 072 après.

Correction : `Code/corriger_moyennes_periode.py` remplace la condition dans les 72 champs concernés par la même fenêtre cumulée que les courbes. `Time Period Column` est conservé, car il construit le menu des périodes et sa surbrillance. Les deux classeurs sont corrigés, et une copie de chaque version d'avant est gardée dans `Data Source/Sauvegardes`.

Vérification des libellés : les 5 groupes d'indicateurs et les 5 périodes du paramètre sont écrits à l'identique dans les 520 formules qui les testent. Aucune traduction divergente ne vide un graphique.

## 7. Documentation bilingue
`Docs/construire_documentation.py` produit un PDF français et un PDF anglais. `README2.md`, `Docs/data_dictionary.md`, `Docs/design_choices_and_fixes.md`, `Docs/publishing_guide.md` et `Portfolio/project_description_EN.md` sont les versions anglaises des documents.

## Limite
Toutes les données sont simulées : le tableau de bord montre une méthode d'analyse concurrentielle, pas une situation de marché réelle.
