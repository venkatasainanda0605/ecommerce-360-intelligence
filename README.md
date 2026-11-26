# E-Commerce 360° Intelligence

### End-to-End E-Commerce Data Quality, Customer Analytics & Business Intelligence

An end-to-end data analytics portfolio project using the public Olist Brazilian E-Commerce dataset. The project transforms raw transactional data into a validated analytical model and six interactive Power BI dashboards.

**Technology Stack:** Python · pandas · NumPy · SQLite · SQL · Power BI · DAX · Git

## Project Overview

The goal is to analyze e-commerce performance across six business areas:

- Executive sales and order performance
- Customer purchasing behavior and segmentation
- Customer cohort retention
- Geographic merchandise distribution
- Delivery reliability and customer experience
- Product and category performance

The project emphasizes data quality, reproducible transformations, relational modeling, validated business metrics, and interactive dashboard design.

## Dataset

**Source:** Olist Brazilian E-Commerce Public Dataset

The dataset contains approximately 100,000 orders and related customers, order items, payments, reviews, products, sellers, and geographic records from 2016–2018.

The original dataset is publicly available through [Kaggle — Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).

Raw datasets and generated databases are excluded from this repository. Source data must be obtained separately to reproduce the analysis.

## Data Pipeline

1. Profile raw CSV files and inventory table structures.
2. Audit missing values, duplicate keys, and referential integrity.
3. Clean transactional data and prepare analysis-ready tables.
4. Load cleaned records into SQLite.
5. Build relational fact and dimension tables.
6. Validate operational and financial business metrics.
7. Build customer cohort and historical value-segmentation models.
8. Export analytical tables for Power BI.
9. Create and validate interactive Power BI reports.

The pipeline is implemented across eight Python scripts and seven SQL files. See the `python/` and `sql/` directories.

## Data Model
![Power BI Data Model](docs/screenshots/07_data_model.png)

![Power BI Data Model](docs/screenshots/08_data_model.png)

![Power BI Data Model](docs/screenshots/09_data_model.png)

The main analytical model separates order-level and order-item-level facts.

- `fact_orders` supports order counts, delivery analysis, and order-level review scores.
- `fact_order_items` supports merchandise value, freight, product demand, and category analysis.
- Customer, product, seller, date, and order-status dimensions support filtering.
- Customer-identity and cohort-activity tables support retention analysis.
- A customer segmentation dimension supports filtering by historical purchase frequency and merchandise value.

The Power BI semantic model uses primarily single-direction relationships to avoid ambiguous filter paths. Product-aware measures handle selected order-level metrics in product-category contexts.

## Key Validated Metrics

| Metric | Result |
|---|---:|
| Total Orders | 99,441 |
| Delivered Orders | 96,478 |
| Delivered Merchandise | R$13,221,498.11 |
| Delivered Buyers | 93,358 |
| Repeat Buyers | 2,801 |
| Repeat Buyer Rate | 3.00% |
| Eligible Deliveries | 96,470 |
| On-Time Deliveries | 89,936 |
| Late Deliveries | 6,534 |
| On-Time Delivery Rate | 93.23% |
| Average Delivery Duration | 12.56 days |
| Average Order Review Score | 4.09 / 5 |

Delivered merchandise excludes freight charges. Delivery timing metrics use a validated eligible subset of delivered orders.

## Power BI Dashboards

### 1. Executive Overview
Business KPIs, monthly merchandise performance, regional rankings, product categories, dynamic metric selection, bookmarks, and collapsible filters.

## Power BI Dashboards

### 1. Executive Overview

Business KPIs, monthly merchandise performance, regional
rankings, product categories, dynamic metric selection,
bookmarks, and collapsible filters.
![Executive Overview Dashboard](docs/screenshots/01_executive_overview.png)


### 2. Customer Intelligence
Delivered buyers, repeat purchase behavior, historical purchase-frequency segments, customer value tiers, and acquisition trends.
![Customer Intelligence](docs/screenshots/02_customer_intelligence.png)


### 3. Customer Cohort Analysis
Monthly acquisition cohorts, repeat-purchase retention heatmap, acquisition filters, and cohort-age comparisons.
![Customer Cohort Analysis](docs/screenshots/03_customer_cohorts.png)

### 4. Geographic Sales
Brazilian customer-state merchandise map, top states, top cities, delivery performance, and regional drillthrough navigation.
![Geographic Sales](docs/screenshots/04_geographic_sales.png)

### 5. Delivery & Customer Experience
On-time delivery, late orders, delivery duration, monthly reliability trends, and customer reviews by delivery outcome.
![Delivery & Customer Experience](docs/screenshots/05_delivery_experience.png)

### 6. Product Performance
Delivered merchandise, units, distinct products, category rankings, merchandise trends, category contribution, and a detailed performance table.
![Product Performance](docs/screenshots/06_product_performance.png)

**Interactive Features:** Report-page tooltips, state-level drillthrough, slicers, cross-filtering, dynamic DAX measures, bookmarks, and date intelligence.

## Business Findings

**Delivery reliability and satisfaction:** On-time deliveries had an average order review score of 4.29/5, compared with 2.27/5 for late deliveries, a difference of 2.02 points. This is a descriptive association, not evidence of causation.

**Customer repeat purchasing:** Of 93,358 observed delivered buyers, 2,801 had two or more delivered orders, producing a repeat buyer rate of approximately 3.00% within the dataset.

**Geographic concentration:** São Paulo is a major contributor to delivered merchandise, with approximately R$5.07 million in observed delivered merchandise.

## Data Quality and Validation

The project includes:

- Missing-value and duplicate-key audits
- Primary-key and foreign-key checks
- Order-status and eligibility validation
- Python/SQL reconciliation
- Customer-identity and cohort validation
- Independent Power BI KPI reconciliation
- Interactive dashboard QA

Supporting audit outputs are stored in `reports/`. Cleaning and modeling decisions are documented in `docs/`.

## Limitations

- The historical dataset does not represent current e-commerce performance.
- Customer repeat behavior is limited to the observed data period.
- Cohort retention represents observed repeat purchasing, not complete lifetime retention.
- Orders can contain products from multiple categories, so category-level distinct order counts may overlap.
- Review scores may be unavailable for some orders.
- Associations between delivery timeliness and review scores should not be interpreted causally.
- Product units are represented by order-item records.
- Customer location reflects recorded customer geography, not a precise delivery address.

## Reproducibility

**Environment:** Python 3.14, with dependencies recorded in `requirements.txt`.

The original Olist CSVs must be downloaded into the project's raw-data directory before processing.

Python scripts are organized numerically in `python/`, and analytical SQL scripts are in `sql/`.

A verified end-to-end execution order, including database initialization and customer-model dependencies, will be documented after the final clean-run audit.

Power BI uses local analytical CSV exports; refresh paths may need updating when the repository is opened on another computer.

## Repository Organization

- `python/` — Profiling, cleaning, database modeling, exports and customer analytics
- `sql/` — Analytical model and validation queries
- `powerbi/` — Final Power BI report and custom theme
- `docs/` — Methodology, data-cleaning decisions and dashboard documentation
- `reports/` — Data-quality and model-validation summaries
- `requirements.txt` — Python dependencies

## Portfolio Skills Demonstrated

Python data processing · SQL analytics · Data quality validation · Star-schema modeling · DAX · Power BI dashboard design · Cohort analysis · Customer segmentation · KPI reconciliation · Business storytelling

---

**Dataset attribution:** Olist Brazilian E-Commerce Public Dataset, distributed on Kaggle.

[def]: docs/screenshots/02_customer_intelligence.png