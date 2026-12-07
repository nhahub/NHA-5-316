# NHA-5-316
# 🏭 FactoRics — Industrial Downtime & Efficiency Intelligence Platform

![FactoRics Project Roadmap](Graduation Project -- FactoRics/Pics/FactoRics Infograph.jpg)

## 📌 Project Overview
**FactoRics** is an end-to-end industrial data analytics and predictive intelligence platform designed to monitor production efficiency, diagnose unplanned downtime, and forecast operational risks in Egyptian factories. Inspired by national industrial support initiatives, the system provides an early-warning framework to identify sub-optimal performance before it escalates into severe production losses.

* **Author:** Aisha Mohamed Kamel
* **Program:** Digital Egypt Pioneers Initiative (DEPI) — Data Analysis Track
* **Cohort & Group:** `ONL5_DAT3-G4` | Group `316`
* **Repository:** [NHAHub/NHA-5-316](https://github.com)

---

## 🏗️ 4-Layer System Architecture & Data Flow

The project implements a structured end-to-end data pipeline integrating **Python**, **SQL Server**, **Power BI**, and **Tableau**:

```mermaid
flowchart LR
    A[Raw Excel Data<br/>4 Production Sheets] --> B[Python OOP Cleaning<br/>01_Data_Cleaning.py]
    B --> C[(SQL Server DB<br/>FactoRicsDB)]
    C --> D[Master View<br/>vw_Daily_ML_Dataset]
    D --> E[Python ML & EDA<br/>02_Analytics_and_ML.py]
    B --> F[Power BI<br/>Operational Dashboard]
    E --> F
    E --> G[Tableau<br/>Executive Dashboard]
```

### 1. Data Processing & Feature Engineering (`Python`)
* Built a custom Object-Oriented Programming (`OOP`) pipeline (`ProductionDataCleaner`) to standardize schemas, resolve midnight timestamp rollovers (`Hour 23` to `00`), convert `HH:MM:SS` strings into decimal hours, and eliminate duplicate records.
* Applied **IQR Winsorization** to manage extreme daily production outliers without losing operational records.
* Engineered downtime classifications based on statistical boxplot distribution (`5-minute / 0.083h` threshold) to separate **Minor Stoppages** (`<= 5 mins`) from **Major Downtime** (`> 5 mins`) events.

### 2. Relational Storage & Querying (`SQL Server / T-SQL`)
* Ingested the four cleaned datasets into `FactoRicsDB`.
* Developed T-SQL queries to aggregate daily micro-stoppages, flag sub-optimal operational days (`efficiency < 75%`), and evaluate hourly shift performance.
* Built a unified master view (`vw_Daily_ML_Dataset`) joining daily production summaries with aggregated downtime logs to feed the Machine Learning layer.

### 3. Exploratory Data Analysis & Machine Learning (`Scikit-Learn`)
* **Daily Baseline Model:** Trained a `RandomForestRegressor` on daily aggregated records (`n=59`) alongside a sequential `GradientBoostingRegressor` to forecast next-day downtime and expected production units.
* **Optimized Hourly Model:** Scaled granularity to the hourly level (`n=265`) using a `StandardScaler` + `Ridge Regression` pipeline validated via **5-Fold Cross-Validation**, achieving a **Mean R² Score of 0.9166** (up to **0.9513**) and a **Mean MAE of 3.64%**.

### 4. Dual-BI Visualization Layer (`Power BI` & `Tableau`)
* **Power BI (Operational Monitoring):** Built on a Star Schema (`DimDate`) with custom DAX measures for maintenance and production engineers to track hourly efficiency dips, micro-stoppage counts, and ML prediction alignment.
* **Tableau (Executive Storytelling):** Designed for senior leadership to monitor overall efficiency trends against the `75%` safety threshold and `< 50%` critical risk zone across product types.

---

## 🗄️ Database Schema (Entity-Relationship Diagram)

```text
                       +-----------------------------------+

                       |             DimDate               |
                       |-----------------------------------|
                       | PK | Date (DATE)                  |
                       +-----------------------------------+
                                         | 1
                                         |
            +----------------------------+----------------------------+

            | *                          | *                          | *
            v                            v                            v
+-----------------------+    +-----------------------+    +-----------------------+

| DailyOperationSummary |    | HourlyOpBreakdown     |    | DowntimeEventLog      |
|-----------------------|    |-----------------------|    |-----------------------|
| PK | date             |    | PK,FK | date          |    | PK | downtime_id      |
|    | product_type_l   |    | PK    | hour_start    |    | FK | date             |
|    | units_produced   |    |       | hour_end      |    |    | downtime_start_t |
|    | efficiency       |    |       | monitored_time|    |    | downtime_end_t   |
|    | vol_per_hour     |    |       | operation_time|    |    | downtime_time    |
|    | monitored_time   |    |       | downtime_h    |    |    | downtime_category|
|    | operation_time   |    |       | efficiency    |    |    | minor_downtime_h |
|    | pause_time_dec   |    +-----------------------+    |    | major_downtime_h |
+-----------------------+                | 1              +-----------------------+
                                         |
                                         | 1 (Joined on date + hour_start)
                                         v
                             +-----------------------+

                             | ProcessedHourlyData   |
                             |-----------------------|
                             | PK,FK | date          |
                             | PK    | hour_start    |
                             |       | hour_end      |
                             |       | prod_volume   |
                             +-----------------------+
```

---

## 🔍 Key Analytical Insights
* **Chronic Sub-Optimal Efficiency:** The production line exceeded the `75%` safety threshold on only **4 out of 59 operational days**, with an overall daily average efficiency of **46.52%**.
* **Shift Bottlenecks:** Hourly analysis revealed severe efficiency drops (`< 10%`) at **08:00 AM** (shift startup) and a secondary dip between **12:00 PM and 01:00 PM** (mid-day handover/breaks).
* **Impact of Micro-Stoppages:** Frequent minor stoppages (`<= 5 mins`, totaling **1,215 events**) degrade daily efficiency just as significantly as prolonged major breakdowns (**173 events**).

---

## 📊 Interactive Dashboards

### 1. Operational Monitoring Dashboard (Power BI)
Tracks hourly efficiency, downtime breakdowns, and Ridge Regression prediction alignment.
![Power BI Operational Dashboard](assets/powerbi_dashboard.png)

### 2. Executive Production & Risk Overview (Tableau)
Highlights daily efficiency trends, critical risk zones (`< 50%`), and product-level performance.
![Tableau Executive Dashboard](assets/tableau_dashboard.png)

---

## 📂 Repository Structure

```text
NHA-5-316/
├── 01_Datasets/               # Raw Excel file, cleaned CSVs, and ML prediction outputs
├── 02_Python_Scripts/         # 01_Data_Cleaning.py & 02_Analytics_and_ML.py
├── 03_SQL_Queries/            # FactoRics_Queries.sql (T-SQL schema, KPIs, and Master View)
├── 04_Dashboards/             # Power BI (.pbix / .pdf) & Tableau (.twbx) files
├── assets/                    # Roadmap infographic, dashboard screenshots, and EDA plots
├── FactoRics_Project_Proposal.pdf
├── FactoRics_Technical_Documentation.pdf
└── README.md
```

---

## 🚀 Limitations & Future Enhancements
* **Sample Size Expansion:** Expanding daily operational logs beyond 59 days and capturing root-cause failure codes (mechanical vs. electrical) will further strengthen daily time-series forecasting.
* **Financial Risk Integration:** Connecting unit production costs and revenue margins to transform operational downtime into real-time financial loss estimates for industrial investment funds.
