# Dictionnaire de données — `Data Source/Donnees_concurrence.xlsx`

*English version: [data_dictionary.md](data_dictionary.md)*

Entreprises (toutes fictives) : **QuickBite** (l'entreprise analysée), **Delivio**, **Urbeat**, **Gourmio**, **Platéo**.
Clés communes : `real_date` (date, minuit) et `company`. La colonne `date` est identique à `real_date` ; elle est gardée parce que certains calculs Tableau l'utilisent.

| Feuille | Colonnes | Règles |
|---|---|---|
| company_operations | avg_delivery_time_min, restaurant_partners, active_drivers, coverage_area_sq_miles, orders_per_day, customer_rating | commandes : tendance + saisonnalité hebdomadaire (pic le samedi) ; livreurs ≈ commandes / 8,5 ; note entre 1 et 5 |
| company_pricing | avg_delivery_fee ($), service_fee_percentage, surge_pricing_frequency, avg_order_value ($), discount_frequency | taux entre 0 et 1 ; majoration plus fréquente le week-end |
| app_metrics | daily_app_downloads, app_store_rating, daily_reviews, app_ranking_food, total_installs_estimate | installations = cumul des téléchargements ; classement : meilleur rang = plus de téléchargements |
| brand_health | `real date` (avec espace, nom attendu par le classeur), abonnés X/Instagram/TikTok, taux d'engagement, daily_posts, hashtag_mentions, daily_mentions, positive/negative/neutral_mentions, sentiment_score, share_of_voice | mentions = positives + négatives + neutres ; sentiment = (positives + ½ neutres) / total ; part de voix = mentions / mentions du jour (100 %) |
| market_share | week_date, company, market_share | part des commandes de la semaine (100 %) |
| company_hiring | week_ending, real_date, new_job_postings, active_cities, driver/tech/operations_job_postings, estimated_hiring_budget | offres = livreurs + tech + opérations ; budget ≈ 38 k$ / 140 k$ / 75 k$ par poste |
| company_events | date, real_date, company, event_type, description, impact_score | environ une actualité tous les 9 jours, avec un effet sur les indicateurs pendant 4 à 45 jours |
| analysis_metrics | real_date, Metrics | les 5 groupes du menu (Opérations, Prix, Réseaux sociaux, Application, Actualités) |
