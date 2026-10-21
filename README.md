# Context-Aware Predictive Business Intelligence for Early Detection of NHS RTT Service Pressure

## Project Overview

This repository contains the Python-based implementation of an MSc Data Science dissertation at Coventry University.

The research investigates whether combining historical waiting-time performance, pathway activity, backlog composition, and contextual indicators can improve early detection of NHS Referral to Treatment (RTT) service pressure.

## Research Question

**Does context-aware multivariate RTT analysis improve next-month deterioration prediction compared with waiting-time-only monitoring?**

## Research Objectives

1. Construct a reproducible longitudinal NHS RTT dataset at provider–treatment specialty–month level.
2. Develop historical, seasonal, and multi-indicator features.
3. Predict significant next-month deterioration in 18-week RTT performance.
4. Compare predictive models with waiting-time-only and Statistical Process Control (SPC)-style baselines.
5. Develop a prototype Business Intelligence dashboard displaying prioritised warnings and supporting evidence.

## Dataset

- **Source:** NHS England monthly Referral to Treatment (RTT) full-extract CSV files.
- **Research period:** April 2022 – July 2026.
- **Coverage:** 52 monthly extracts.
- **Unit of analysis:** Provider–treatment specialty–month.
- **RTT categories:** Completed admitted pathways (Part_1A), completed non-admitted pathways (Part_1B), incomplete pathways (Part_2), incomplete pathways with DTA (Part_2A), and new RTT periods (Part_3).

The original NHS RTT datasets are publicly available. Raw data files are maintained locally and excluded from this repository.

## Methodology

The project follows a quantitative comparative research design involving:

- Data ingestion, cleaning, validation, and longitudinal panel construction.
- Exploratory data analysis and feature engineering.
- Logistic Regression and Random Forest modelling, with optional XGBoost.
- Comparison against waiting-time-only and SPC-style baselines.
- Chronological rolling-origin model evaluation.
- Evaluation using precision, recall, F1, PR-AUC, false-alert rate, and warning timeliness.
- Development of an interpretable BI dashboard prototype.

## Project Structure

- `data/` — Local raw and processed datasets (excluded from Git).
- `notebooks/` — Exploratory analysis and experimental notebooks.
- `scripts/` — Reproducible Python processing and validation scripts.
- `reports/` — Data-quality reports and analysis outputs.
- `.gitignore` — Rules excluding unnecessary local files from version control.

## Current Progress

### Initial Data Exploration and Validation

- Identified all 52 required reporting months.
- Verified the integrity of 53 downloaded ZIP archives, including the additional August 2026 extract.
- Confirmed consistency of the 121-column schema across all 53 files.
- Identified and examined the five RTT part types.
- Investigated aggregate treatment-specialty rows and commissioner records.
- Validated April 2022 pathway totals and 18-week RTT performance.
- Verified reporting-period consistency after normalising capitalisation.
- Completed automated Part_2 validation across all 52 research months, with no months flagged by the implemented checks.

### Next Phase

Develop the reproducible data-processing pipeline and construct the provider–treatment specialty–month longitudinal dataset.

## Tools and Technologies

Python 3.11, Pandas, Jupyter Notebook, Visual Studio Code, and Git/GitHub.

Scikit-learn and additional modelling and visualisation tools will be incorporated during subsequent project stages.

## Research Status

**In progress — MSc Data Science dissertation**

**Dissertation submission deadline:** 14 December 2026.

The predictive modelling results and dashboard evaluation have not yet been completed.
