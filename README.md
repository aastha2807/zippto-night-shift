# Gujarat Mandi Price Analysis

### Best Time and Place to Sell Crops in Gujarat

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-EDA-150458?style=for-the-badge&logo=pandas&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8.0+-4479A1?style=for-the-badge&logo=mysql&logoColor=white)
![Power BI](https://img.shields.io/badge/Power_BI-Dashboard-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)

> **Data disclosure:** This project uses **synthetic data** modeled on real [AGMARKNET](https://agmarknet.gov.in) Gujarat price patterns, seasonal trends and mandi names. All findings describe these modeled patterns, **not real recorded transactions**.

---

## 1. Business Problem

Farmers and agri-traders often sell at the wrong time or in the wrong market. This project analyses six years of mandi (APMC market) prices to answer:

> **For cotton, groundnut, cumin and wheat in Gujarat, which months and mandis offer the best prices, and how volatile are those prices?**

The analysis covers seasonal trends, mandi comparison, price gaps between markets, volatility and year-over-year change.

## 2. Dataset

**Source and collection process.** The intended source was AGMARKNET / data.gov.in. Because live data could not be retrieved, a synthetic dataset was generated with `python/01_generate_data.py`, based on real seasonal price patterns and Gujarat mandi names. Data-quality problems (duplicates, zero prices, inconsistent names, outliers and missing values) were injected on purpose so the cleaning pipeline could be demonstrated.

| Attribute | Details |
|-----------|---------|
| Period | January 2019 to December 2024 |
| Crops | Cotton, Groundnut, Cumin (Jeera), Wheat |
| Raw records | 4,075 |
| Clean records | 4,011 |
| Mandis / districts | 32 APMC mandis across 16 districts |
| Price unit | ₹ per quintal (100 kg) |

**Columns**

| Column | Description |
|--------|-------------|
| `date`, `year`, `month`, `month_name` | Transaction date and its parts |
| `district`, `mandi` | Location of the market |
| `crop`, `variety` | Crop and its variety |
| `min_price`, `max_price`, `modal_price` | Minimum, maximum and most common price (₹/quintal) |
| `price_range`, `price_range_pct` | `max_price - min_price`, and that range as a % of modal price |
| `quarter`, `quarter_label`, `year_month` | Derived time fields (Q1-Q4, `YYYY-MM`) |

## 3. Technology Stack

| Tool | Purpose |
|------|---------|
| Python (Pandas, NumPy) | Data generation, cleaning and exploratory analysis |
| MySQL 8.0+ | Database and analysis queries (CTEs and window functions need 8.0 or later) |
| Power BI Desktop | Interactive dashboard and DAX measures |
| HTML / CSS / JavaScript | Supplementary web dashboard that runs in any browser |
| Git and GitHub | Version control and publishing |

## 4. Data Cleaning Process

| Step | Action | Result |
|------|--------|--------|
| 1 | Remove duplicate rows | 19 removed |
| 2 | Standardise crop names (for example `cotton` to `Cotton`) | Consistent names |
| 3 | Parse and validate dates | Valid date column |
| 4 | Remove zero or negative minimum prices | 30 removed |
| 5 | Remove extreme outliers using 3×IQR per crop | 15 removed |
| 6 | Fill missing `modal_price` with the crop-month median | 60 values imputed |
| 7 | Create derived columns (price range, quarter, `year_month`) | Analysis-ready fields |

**4,075 raw records became 4,011 clean records** (64 removed). The 60 imputed modal prices (about 1.5% of the data) are estimates, not observed prices. The crop-month median was used because prices are seasonal, so it is more accurate than a single overall average.

## 5. Analysis Methodology

**Python:** descriptive statistics per crop, monthly and quarterly average prices, mandi-wise averages, year-over-year trends, and volatility measured with the **coefficient of variation (CV%)**. CV% is used instead of standard deviation because it makes crops with very different price levels (cumin vs wheat) comparable.

**SQL:** 15 queries in `sql/02_analysis_queries.sql` using `GROUP BY`, CTEs, window functions (`RANK`, `ROW_NUMBER`, `LAG`), `CASE` statements, subqueries and pivot-style aggregation. They cover monthly trends, best mandis, crop comparison, price gaps, volatility, year-over-year change and best month-mandi combinations.

## 6. Key Findings

These are the **observed results** from the analysis of the synthetic dataset.

**Best month and best mandi by crop (average modal price)**

| Crop | Best month | Best mandi | Volatility (CV%) |
|------|-----------|-----------|------------------|
| Cotton | December (₹7,104) | Amreli (₹6,585) | 9.54% (Medium) |
| Groundnut | December (₹7,133) | Upleta, Rajkot (₹6,982) | 6.77% (Low) |
| Cumin | April (₹31,905) | Mehsana (₹26,142) | 19.09% (High) |
| Wheat | May (₹2,750) | Anand (₹2,624) | 8.54% (Medium) |

**Year-over-year change (2019 to 2024 average modal price)**

| Crop | 2019 | 2024 | Change |
|------|------|------|--------|
| Cotton | ₹5,827 | ₹6,836 | +17.3% |
| Groundnut | ₹6,366 | ₹7,129 | +12.0% |
| Cumin | ₹21,860 | ₹26,633 | +21.8% |
| Wheat | ₹2,295 | ₹2,796 | +21.8% |

**Price gap between the highest and lowest mandi:** Cumin ₹10,580/quintal (about 43%), Cotton ₹2,200, Groundnut ₹1,600, Wheat ₹580.

## 7. Recommendations and Assumptions

These are **interpretations** of the findings above, not guarantees.

- **Cotton and Groundnut:** December showed the highest average prices in this dataset.
- **Cumin:** April showed the highest prices, but it is also the most volatile crop with the widest gap between mandis, so choosing the market matters most here.
- **Wheat:** May showed the highest average prices. Prices may be supported by minimum support price (MSP) and storage, but this is an assumption that was not tested in this data.
- A higher historical average does **not** guarantee a higher future price. Weather, policy, supply and global demand all affect prices.

## 8. Dashboard

**Web dashboard:** open [`powerbi/dashboard.html`](powerbi/dashboard.html) in any browser. It includes crop, year and district slicers, KPI cards, monthly trend lines, a top-10 mandi ranking, volatility bars, a price-vs-volatility scatter plot, a crop × month heatmap and best-opportunity cards.

**Power BI:** the report is designed as 5 pages. The setup guide is in [`powerbi/POWERBI_SETUP.md`](powerbi/POWERBI_SETUP.md) and the DAX measures are in [`python/03_powerbi_dax_measures.py`](python/03_powerbi_dax_measures.py).

| Page | Content |
|------|---------|
| Overview | KPI cards (records, crops, mandis, average modal price), monthly trends, crop comparison |
| Mandi Ranking | Top 10 mandis by average modal price |
| Price Trends | Year-over-year and quarterly analysis |
| Volatility | CV% by crop and mandi, crop × month heatmap |
| Best Opportunities | Best observed month and mandi for each crop |

<!-- Add your screenshots to powerbi/screenshots/ and the .pbix file to powerbi/, then uncomment:
![Overview](powerbi/screenshots/overview.png)
![Mandi Ranking](powerbi/screenshots/mandi_ranking.png)
-->

## 9. Project Structure

```
gujarat-mandi-analysis/
├── data/
│   ├── raw_gujarat_mandi_prices.csv        # raw data with quality issues
│   ├── cleaned_gujarat_mandi_prices.csv    # input for MySQL and Power BI
│   └── eda_summary.txt                     # EDA output
├── python/
│   ├── 01_generate_data.py                 # synthetic data generation
│   ├── 02_clean_and_eda.py                 # cleaning and exploratory analysis
│   ├── 03_powerbi_dax_measures.py          # DAX measures reference
│   └── 04_analysis_notebook.py             # analysis walkthrough
├── sql/
│   ├── 01_schema.sql                       # database and table creation
│   └── 02_analysis_queries.sql             # 15 analysis queries
├── powerbi/
│   ├── dashboard.html                      # web dashboard
│   └── POWERBI_SETUP.md                    # Power BI build guide
├── docs/
│   └── interview_qa.md                     # interview preparation notes
└── README.md
```

## 10. How to Reproduce

**Requirements:** Python 3.10+, MySQL 8.0+, Power BI Desktop (optional).

```bash
pip install pandas numpy

python python/01_generate_data.py     # creates data/raw_gujarat_mandi_prices.csv
python python/02_clean_and_eda.py     # creates the cleaned CSV and eda_summary.txt
```

**MySQL**
1. Run `sql/01_schema.sql` to create the database and table.
2. Import `data/cleaned_gujarat_mandi_prices.csv` using MySQL Workbench's Table Data Import Wizard.
3. Run `sql/02_analysis_queries.sql`.

**Power BI**
1. Open Power BI Desktop and choose **Get Data > Text/CSV**, then select the cleaned CSV.
2. Set the `date` column type to Date.
3. Add the DAX measures from `python/03_powerbi_dax_measures.py`.
4. Build the pages described in `powerbi/POWERBI_SETUP.md`.

## 11. Limitations

1. **Synthetic data:** the findings reflect modeled seasonal patterns. Real AGMARKNET data may give different results.
2. **Small sample per mandi:** there are about 125 records per mandi over six years (4,011 records across 32 mandis), so mandi-level and month-level comparisons rest on few observations and should be treated as indicative.
3. **Imputed values:** 60 modal prices were estimated using crop-month medians.
4. **No quality grading:** prices vary by variety and grade, which the dataset only partly captures.
5. **No market costs:** transport, commission and mandi fees are not included.
6. **Historical only:** past prices do not predict future prices.

## 12. Next Steps

- Replace the synthetic data with real AGMARKNET data from [data.gov.in](https://data.gov.in) and rerun the pipeline.
- Add MSP (Minimum Support Price) as a benchmark.
- Add rainfall data and a time-series forecast (ARIMA or Prophet).

---

Built by **Aastha Parmar** (BE Information Technology) | GitHub: [@aastha2807](https://github.com/aastha2807)
