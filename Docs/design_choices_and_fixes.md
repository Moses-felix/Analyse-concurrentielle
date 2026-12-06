# Design choices and fixes compared with the original workbook

*Version française : [choix_et_corrections.md](choix_et_corrections.md)*

Original workbook: *Dynamic Competitor Analysis Dashboard* by Stephanie N. Anyama (Tableau Public, profile neto.anyama), on Q3 2025 data.

## 1. Fictional competitors
The original workbook attached invented figures to real meal delivery companies: market shares, ratings, hiring… It also attributed "news" to them, including a lawsuit and takeover rumours.

Publishing that data in a portfolio could mislead people, or even harm those companies. The four competitors are therefore now called **Delivio, Urbeat, Gourmio and Platéo**, all fictional, like QuickBite. The renaming applies to the data, parameters, formulas and sheet names. The dashboard also states "Données simulées" (simulated data).

## 2. Consistent data
| Problem in the original data | Fix |
|---|---|
| Total daily share of voice between 104% and 130% | share of the day's mentions: exactly 100% |
| Market share unrelated to orders (QuickBite at 2% with as many orders as its competitors) | share of the week's orders: exactly 100% |
| "Total installs" going down from one day to the next | cumulative downloads: never decreasing |
| App Store ranking drawn at random (1 to 24), unrelated to downloads | ranking based on downloads, distinct ranks |
| Job postings ≠ drivers + tech + operations (rounding gaps) | exact sum |
| `date` and `real_date` columns 33 days apart, used alternately by the calculations | a single date (both columns are identical) |
| News with no effect on the metrics | each news item changes the relevant metrics: download spike, lower fees, more mentions… |
| Data frozen on July–September 2025 | rolling window of the last 91 days, updated daily |

## 3. French translation
- **Text**: everything visible is translated (titles, tooltips, instructions).
- **Values**: the metric groups (Opérations, Prix, Réseaux sociaux, Application, Actualités), the periods (1 jour … 3 mois) and the metric names are translated the same way everywhere: in parameters, formulas and filters.
- **Ranking**: 1er, 2e… instead of 1st, 2nd…
- **Background image**: redrawn in French. The original is kept in `Images/Fond_original_EN.png`.
- **Period**: "Q3 2025" is replaced with a label rewritten on every refresh ("Données simulées · 91 jours au …").

## 4. Credits
"Adapté par Moise Hounmenou" with a photo linking to the portfolio, and "Design : Stephanie N. Anyama" in the sidebar.

## 5. Two sizes
- 1400 × 950 for Tableau Public.
- 1592 × 1080 for presentation mode on a Full HD screen: same ratio, objects and fonts scaled × 1.137.

## 6. Period averages (December 2026)
In the original workbook, the comparison cards (QuickBite banner and the four competitor cards) computed `AVG(IF [Period] = [Time Period Column] …)`. But `Time Period Column` puts each day into **a single** slice: 0–7 days, 8–30, 31–60, 61–90. As a result:

| Selected period | Days actually averaged before | After |
|---|---|---|
| 1 week | last 7 days | last 7 days |
| 1 month | days 8 to 30 (without the last week) | last 30 days |
| 2 months (default) | days 31 to 60 | last 60 days |
| 3 months | days 61 to 90 | last 90 days |

The curves and the "sur les derniers …" ("over the last …") label used the cumulative window, so the cards and the curves did not describe the same period. Example as of Dec 4, 2026: QuickBite orders per day over 2 months, 106,994 before, 109,072 after.

Fix: `Code/corriger_moyennes_periode.py` replaces the condition in the 72 affected fields with the same cumulative window as the curves. `Time Period Column` is kept because it builds the period menu and its highlighting. Both workbooks are fixed, and a copy of each previous version is kept in `Data Source/Sauvegardes`.

Label check: the 5 metric groups and 5 periods of the parameter are written identically in the 520 formulas that test them. No diverging translation leaves a chart empty.

## 7. Bilingual documentation
`Docs/construire_documentation.py` produces a French PDF and an English PDF. `README2.md`, `Docs/data_dictionary.md`, `Docs/design_choices_and_fixes.md`, `Docs/publishing_guide.md` and `Portfolio/project_description_EN.md` are the English versions of the documents.

## Limitation
All data is simulated: the dashboard demonstrates a competitor analysis method, not a real market situation.
