# Data dictionary — `Data Source/Donnees_concurrence.xlsx`

*Version française : [dictionnaire_donnees.md](dictionnaire_donnees.md)*

Companies (all fictional): **QuickBite** (the company analysed), **Delivio**, **Urbeat**, **Gourmio**, **Platéo**.
Common keys: `real_date` (date, midnight) and `company`. The `date` column is identical to `real_date`; it is kept because some Tableau calculations use it.

| Sheet | Columns | Rules |
|---|---|---|
| company_operations | avg_delivery_time_min, restaurant_partners, active_drivers, coverage_area_sq_miles, orders_per_day, customer_rating | orders: trend + weekly seasonality (Saturday peak); drivers ≈ orders / 8.5; rating between 1 and 5 |
| company_pricing | avg_delivery_fee ($), service_fee_percentage, surge_pricing_frequency, avg_order_value ($), discount_frequency | rates between 0 and 1; surge pricing more frequent at weekends |
| app_metrics | daily_app_downloads, app_store_rating, daily_reviews, app_ranking_food, total_installs_estimate | installs = cumulative downloads; ranking: best rank = most downloads |
| brand_health | `real date` (with a space, the name the workbook expects), X/Instagram/TikTok followers, engagement rates, daily_posts, hashtag_mentions, daily_mentions, positive/negative/neutral_mentions, sentiment_score, share_of_voice | mentions = positive + negative + neutral; sentiment = (positive + ½ neutral) / total; share of voice = mentions / mentions that day (100%) |
| market_share | week_date, company, market_share | share of the week's orders (100%) |
| company_hiring | week_ending, real_date, new_job_postings, active_cities, driver/tech/operations_job_postings, estimated_hiring_budget | postings = drivers + tech + operations; budget ≈ $38k / $140k / $75k per position |
| company_events | date, real_date, company, event_type, description, impact_score | about one news item every 9 days, affecting the metrics for 4 to 45 days |
| analysis_metrics | real_date, Metrics | the 5 menu groups (Opérations, Prix, Réseaux sociaux, Application, Actualités) |
