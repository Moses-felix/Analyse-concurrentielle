# Dynamic competitor analysis — Tableau

*Version française : [description_projet.md](description_projet.md)*

## Short text (portfolio card)
QuickBite against 4 competitors: some twenty metrics, 4 periods, news. A parameter-driven Tableau dashboard with consistent Python data refreshed every day.

## Long text
**Business question.** Where does QuickBite, a (fictional) meal delivery service, stand against its four competitors, and what explains the gaps?

**What I did.**
- **Adapted an advanced Tableau dashboard**, original design by Stephanie N. Anyama: 134 sheets, zones shown or hidden by parameters, metric-group and period selectors.
- **Data integrity**:
  - real companies, shown with invented figures, were replaced with fictional competitors;
  - market shares and shares of voice fixed to sum to 100%;
  - cumulative installs, App Store ranking consistent with downloads.
- **Fixed a flaw in the original workbook**: the comparison cards only averaged one slice of the selected period (days 31 to 60 for "2 months"). 72 fields now use the same cumulative window as the curves.
- **Stable Python generator**: 8 linked tables over a rolling 91-day window, with 14 blocking checks. Each news item has a visible effect on the metrics.
- **Full French translation**, including the background image, redrawn in Python.
- **Automation**:
  - a daily Windows task updates the Excel file, the extracts of both workbooks (Hyper API) and the OneDrive copy;
  - optionally, GitHub Actions and Google Sheets handle the online refresh.
- **Documentation** in French and English (PDF and Markdown).

**Tools.** Tableau Desktop Public Edition (parameters, dynamic zone visibility, LOD), Python (pandas, numpy, Pillow, Tableau Hyper API, ReportLab), Windows Task Scheduler, OneDrive, GitHub Actions.

## Interview questions to prepare
1. How does dynamic zone visibility driven by parameters work?
2. Why did you replace the real company names?
3. How do you guarantee the past does not change when the data is regenerated?
4. How do you read share of voice and relate it to sentiment?
5. How did you spot that the cards and the curves did not cover the same period?
