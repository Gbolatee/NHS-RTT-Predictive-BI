# Context-Aware Predictive Business Intelligence for Early Detection of NHS RTT Service Pressure

**MSc Data Science Dissertation | Coventry University**

**Author:** Oluwatosin Gbolabo  
**Research period:** April 2022 – July 2026  
**Submission:** December 2026  
**Project status:** Research implementation completed — retrospective evaluation and predictive BI prototype

---

## 1. Project Overview

This repository contains the analytical implementation, experimental results and predictive business intelligence prototype developed for an MSc Data Science dissertation at Coventry University.

The research investigates whether integrating historical waiting-time performance, backlog characteristics, pathway activity and temporal contextual information improves the detection of next-month deterioration in NHS Referral to Treatment (RTT) performance.

The project combines reproducible data engineering, machine learning, statistical process control (SPC), temporal validation and interactive business intelligence visualisation.

The resulting system is a retrospective research prototype intended to support service-level investigation rather than automated clinical or operational decision-making.

## 2. Research Questions

**RQ1:** Does context-aware multivariate RTT analysis improve next-month deterioration prediction compared with waiting-time-only monitoring?

**RQ2:** Which operational activity, backlog, historical and seasonal contextual features, if any, provide additional predictive value beyond current and historical waiting-time indicators when identifying next-month deterioration?

**RQ3:** How do context-aware predictive models compare with waiting-time-only models and statistical process control (SPC)-style monitoring in terms of deterioration detection, false-alert rates and warning timeliness?

## 3. Research Objectives

1. To critically review NHS RTT performance monitoring, elective waiting-list modelling, statistical process control, predictive analytics and context-aware business intelligence in relation to deterioration prediction.
2. To acquire, validate, preprocess and integrate NHS England monthly RTT extracts for April 2022–July 2026 into a reproducible provider–treatment specialty–month dataset.
3. To develop waiting-time, backlog, pathway-activity, historical and seasonal features, and define next-month deterioration using a training-data-based threshold without information leakage.
4. To implement waiting-time-only and context-aware Logistic Regression and Random Forest models, alongside an SPC-style monitoring benchmark.
5. To evaluate the approaches through temporal validation using precision, recall, F1-score, PR-AUC, false-alert rates, warning timeliness and contextual feature-group comparisons.
6. To design and develop a predictive business intelligence dashboard prototype presenting deterioration risk and contextual measures for prioritised investigation.

## 4. Dataset

The research uses publicly available NHS England consultant-led Referral to Treatment monthly full-extract data.

**Official data source:**  
https://www.england.nhs.uk/statistics/statistical-work-areas/rtt-waiting-times/

| Dataset characteristic | Value |
|---|---:|
| Research period | April 2022 – July 2026 |
| Monthly reporting periods | 52 |
| Source archives inspected | 53 |
| Integrated analytical records | 192,623 |
| Eligible backlog observations | 189,548 |
| Labelled prediction observations | 183,198 |
| Total deterioration events | 15,868 |
| Independent-test observations | 24,745 |
| Independent-test deterioration events | 2,024 |
| SPC-eligible test observations | 22,795 |

The additional August 2026 archive was excluded from the analytical study period.

### RTT Source Categories

| Part type | Description |
|---|---|
| Part 1A | Admitted completed pathways |
| Part 1B | Non-admitted completed pathways |
| Part 2 | Incomplete pathways |
| Part 2A | Incomplete pathways with a decision to admit |
| Part 3 | New RTT periods |

The analytical unit is the provider–treatment specialty–month.

Original source archives and intermediate processed datasets are maintained locally and excluded from Git version control. Selected derived evaluation datasets are included to support independent examination of the research findings.

## 5. Research Methodology

The project adopts a quantitative, retrospective and comparative research design.

### 5.1 Data Engineering

- Monthly archive acquisition and integrity validation.
- Source schema and reporting-period verification.
- Validation of the five RTT part types.
- Commissioner-level aggregation.
- Provider–specialty–month panel construction.
- Waiting-time distribution reconstruction.
- Missingness assessment and cross-part reconciliation.
- Calendar-aligned historical feature construction.

### 5.2 Deterioration Definition

A deterioration event is defined as a decline of at least five percentage points in the percentage of incomplete RTT pathways waiting within 18 weeks between consecutive reporting months.

Alternative thresholds of three and ten percentage points were examined during development-stage sensitivity analysis.

The outcome represents an administrative performance measure rather than a clinically validated measure of patient harm.

### 5.3 Predictive Modelling

Logistic Regression and Random Forest were evaluated during model development.

The final independent evaluation compared two Random Forest specifications:

- **Waiting-time-only RF:** Seven predictors.
- **Context-aware RF:** Twenty-three predictors.

The final contextual specification incorporates waiting-time history, near-breach composition, backlog characteristics, pathway activity and cyclical seasonal information.

Both final models use matched hyperparameters and median imputation without additional missingness indicators.

### 5.4 Temporal Validation

| Partition | Outcome period | Observations |
|---|---|---:|
| Training | May 2022 – December 2024 | 115,869 |
| Development validation | January – December 2025 | 42,584 |
| Independent test | January – July 2026 | 24,745 |

The final models were refitted on the combined training and validation population of 158,453 labelled observations.

The final evaluation protocol was frozen before independent-test prediction. The reserved test was not used for model fitting or prediction-based model selection.

### 5.5 Comparative Evaluation

The analytical evaluation includes:

- Average precision and ROC-AUC.
- Precision, recall and F1-score.
- False-positive rates and investigation workload.
- Monthly investigation-capacity scenarios.
- Feature-group ablation.
- Expanding-window temporal validation.
- Provider-cluster bootstrap uncertainty estimation.
- Deterioration-threshold sensitivity analysis.
- Backlog-size sensitivity analysis.
- Individuals and moving-range (XmR) SPC comparison.
- Equal-workload alert evaluation.
- Reporting-month warning precedence.
- Exploratory post-hoc service-size analysis.

## 6. Principal Research Findings

### 6.1 Independent-Test Predictive Performance

| Model | Average precision | ROC-AUC |
|---|---:|---:|
| Waiting-time-only Random Forest | 0.3609 | 0.8367 |
| Context-aware Random Forest | 0.3999 | 0.8692 |

The contextual model achieved a relative average precision improvement of **10.79%**.

The paired provider-cluster bootstrap produced a 95% percentile interval of 0.0255–0.0533 for the absolute average precision difference.

Development-stage feature-group ablation identified backlog information as the largest incremental contributor, followed by pathway activity. Seasonal encoding contributed comparatively little within the evaluated specification.

### 6.2 Investigation-Capacity Comparison

| Monthly investigation budget | Waiting-time RF detections | Context-aware RF detections | Additional detections |
|---|---:|---:|---:|
| 1% | 143 | 149 | +6 |
| 2% | 277 | 294 | +17 |
| 5% | 595 | 621 | +26 |
| 10% | 953 | 1,023 | +70 |

At the 10% monthly investigation budget, both models generated 2,477 alerts.

The contextual model identified 70 additional deterioration events while producing 70 fewer false alerts.

### 6.3 Comparison with Statistical Process Control

The equal-workload comparison was conducted on 22,795 SPC-eligible independent-test observations containing 1,672 deterioration events.

Each approach generated 3,412 alerts.

| Approach | True positives | False positives | Precision | Recall |
|---|---:|---:|---:|---:|
| Waiting-time RF | 966 | 2,446 | 28.31% | 57.78% |
| Context-aware RF | 1,040 | 2,372 | 30.48% | 62.20% |
| XmR SPC | 309 | 3,103 | 9.06% | 18.48% |

The contextual model identified 731 additional deterioration events compared with the specified SPC benchmark at equal investigation workload.

### 6.4 Warning Timeliness

The contextual model identified 260 genuine deterioration events in the predictor reporting month for which an SPC signal was absent in that month but present in the following reporting month.

This demonstrates reporting-month warning precedence rather than verified prospective operational lead time.

### 6.5 Service-Size Analysis

An exploratory post-hoc analysis identified an important operational limitation.

Services with fewer than 50 incomplete pathways represented 14.10% of the independent-test observations but received 51.31% of contextual alerts at the 10% investigation budget.

The contextual model detected 152 additional events among observations with fewer than 200 pathways but 82 fewer events among observations with at least 200 pathways.

Consequently, improved aggregate predictive performance does not necessarily establish superior operational prioritisation across all service sizes.

## 7. Power BI Dashboard Prototype

The project includes a six-page interactive Microsoft Power BI report.

| Page | Purpose |
|---|---|
| 1. Executive Overview | Summarises the research population and principal findings |
| 2. Model Performance | Compares predictive ranking performance |
| 3. Investigation Capacity | Examines detection and false-alert trade-offs |
| 4. Machine Learning versus SPC | Presents matched-workload monitoring comparisons |
| 5. Warning Signals and Timeliness | Examines comparative warning patterns |
| 6. Service-Level Investigation Priorities | Presents prioritised service observations alongside historical operational context |

The historical context dataset contains 189,548 observations covering all 52 study months.

The report integrates frozen predictive results, operational indicators, historical trends and service-level filtering.

### Accessing the Interactive Report

**Power BI report file:**  
`dashboard/NHS_RTT_Early_Warning_Dashboard.pbix`

1. Navigate to the `dashboard` directory in this repository.
2. Select `NHS_RTT_Early_Warning_Dashboard.pbix`.
3. Download the file.
4. Open the report using Microsoft Power BI Desktop.
5. Navigate between the six report pages and use the available filters and interactive visualisations.

Power BI Desktop is available from:

https://www.microsoft.com/en-us/power-platform/products/power-bi/desktop

The report uses imported retrospective research datasets. Refreshing the source data may require reconfiguring the local CSV file paths.

## 8. Repository Structure

| Path | Description |
|---|---|
| `notebooks/` | Data exploration, panel construction, modelling and evaluation notebooks |
| `scripts/` | Source-data validation and quality-assurance scripts |
| `reports/data_quality/` | Monthly validation, reconciliation and missingness reports |
| `outputs/figures/` | Analytical figures |
| `results/final_models/` | Saved models, frozen evaluation protocol and independent-test results |
| `results/powerbi/` | Evaluation and historical datasets supporting the Power BI report |
| `dashboard/` | Interactive Power BI PBIX report |
| `README.md` | Project documentation |
| `.gitignore` | Local dataset, environment and temporary-file exclusions |

### Principal Notebooks

- `01_data_exploration.ipynb` — Initial data exploration, source inspection and validation.
- `02_panel_construction.ipynb` — Analytical panel construction, feature engineering, modelling, comparative evaluation and Power BI data preparation.

### Validation Scripts

- `validate_rtt_months.py`
- `validate_remaining_rtt_parts.py`

### Final Model Artefacts

- `waiting_rf_v3.joblib`
- `context_rf_v3.joblib`
- `evaluation_protocol_v3.json`

The evaluation protocol records the final analytical specification used for independent testing.

## 9. Reproducing the Research

### Prerequisites

- Python 3.11.
- Jupyter Notebook or JupyterLab.
- Git.
- Microsoft Power BI Desktop.
- Original NHS England RTT full-extract archives.

Principal Python libraries include pandas, NumPy, scikit-learn, Matplotlib and Joblib.

### Execution Order

1. Clone or download this repository.
2. Create a local Python virtual environment.
3. Install the required Python dependencies.
4. Download the 52 monthly NHS England RTT full-extract archives.
5. Configure the local raw and processed data directories referenced in the scripts and notebooks.
6. Run the source-data validation scripts.
7. Execute `01_data_exploration.ipynb`.
8. Execute `02_panel_construction.ipynb` sequentially.
9. Review the generated analytical results and Power BI datasets.
10. Open the supplied PBIX report in Power BI Desktop.

The notebooks document the development experiments, final model specification and independent evaluation.

Saved outputs and model artefacts are provided for examination without requiring immediate retraining of the models.

## 10. Tools and Technologies

- Python 3.11
- pandas
- NumPy
- scikit-learn
- Matplotlib
- Joblib
- Jupyter Notebook
- Visual Studio Code
- Microsoft Power BI Desktop
- Power Query
- Data Analysis Expressions (DAX)
- Git and GitHub

## 11. Ethical Considerations

The study uses publicly available, aggregated NHS administrative data.

No individual patient records, interviews or questionnaires were used.

The research distinguishes reported RTT pathways from unique patients and does not infer individual clinical outcomes.

**Coventry University ethical approval reference:** P196912.

The predictive scores should not be interpreted as calibrated clinical probabilities, causal explanations or assessments of individual patient urgency.

## 12. Research Limitations

- Retrospective rather than prospective evaluation.
- Monthly data publication delays.
- Administrative rather than clinical deterioration outcomes.
- Missing operational activity records.
- Limited historical coverage of annual seasonal cycles.
- Potential provider-code and organisational changes.
- Unequal alert allocation across backlog-size groups.
- Uncalibrated predictive scores.
- Comparison against a specific XmR benchmark rather than all SPC methods.
- No formal NHS stakeholder usability or operational effectiveness evaluation.

## 13. Future Research

Future work should investigate:

- Size-aware and impact-sensitive investigation prioritisation.
- Alternative deterioration outcome definitions.
- Prospective and external temporal validation.
- Probability calibration and operational decision utility.
- Alternative SPC monitoring specifications.
- Explainable prediction methods.
- Longer forecasting horizons.
- Stakeholder evaluation and dashboard usability testing.

## 14. Research Conclusion

The findings demonstrate that incorporating operational contextual information improves aggregate next-month RTT deterioration prediction relative to a matched waiting-time-only Random Forest model.

The contextual approach also improves detection at controlled investigation workloads compared with the specified SPC benchmark.

However, the concentration of warnings among smaller services highlights an important distinction between statistical predictive effectiveness and operational prioritisation.

The research provides a reproducible foundation for further development of context-aware predictive business intelligence for NHS elective-care monitoring.

## 15. Academic Use and Citation

Gbolabo, O. (2026). *Context-Aware Predictive Business Intelligence for Early Detection of NHS RTT Service Pressure*. MSc Data Science Dissertation, Coventry University.

**Project repository:**  
https://github.com/Gbolatee/NHS-RTT-Predictive-BI

This project was developed for academic research and retrospective decision-support demonstration. It has not been validated for real-time NHS operational deployment.
