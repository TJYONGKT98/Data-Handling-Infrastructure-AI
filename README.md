Irish Residential Mortgage Arrears: Forecasting Trends
1. Project Overview

This project forecasts trends in Irish residential mortgage arrears using publicly available statistics from the Central Bank of Ireland (CBI). It is an end-to-end machine learning project with four parts:

A gated data pipeline that acquires, validates, transforms and publishes the data.
An exploratory data analysis (EDA), including an exploratory look at repossessions.
A modelling notebook that selects, tunes, tests and documents a one-quarter-ahead forecasting model, with a supporting early-warning layer.
A report that explains the decisions and results.

The forecast and its uncertainty range are intended as trend indicators for portfolio-level monitoring, alongside an organisation's own loan-level information. They are not a substitute for individual loan assessment.

2. Project Objectives
Examine historical residential mortgage arrears and repossession trends in Ireland.
Forecast next-quarter growth in the number of accounts in arrears, separately for owner-occupier (PDH) and buy-to-let (BTL) loans, and compare the result against a persistence baseline.
Explore whether the data can support an early-warning flag for abnormal rises in arrears.
Build the data work as a reproducible pipeline, with validation, tracking, a model card and a run manifest.

Important: The analysis is based on aggregate published statistics. It should not be interpreted as a borrower-level arrears decision or as a replacement for a lender's internal credit-risk processes.

3. Dataset

The project uses the Central Bank of Ireland's Residential Mortgage Arrears and Repossession Statistics, published through data.gov.ie.

Item	Description
Dataset file	moa-open-data.csv
Source	Central Bank of Ireland / data.gov.ie
Approximate size	20,000 rows
Data type	Published residential mortgage arrears and repossession statistics

The publisher revises past figures, so the pipeline records a SHA-256 hash and a data vintage for every raw download. Reproductions should use the same data release as the original analysis where possible. Check the source page for the latest release and metadata before reproducing the analysis.

4. Repository Contents
text
Data-Handling-Infrastructure-AI/
├── 20122703_Sprint1_Trendforecast.ipynb   # Milestone 1: data preparation
├── 20122703_Sprint2_EDA_v2.ipynb          # Milestone 2/3: exploratory analysis
├── MOA_E2E_Pipeline.ipynb                 # Milestone 3: end-to-end pipeline
├── MOA_Modelling.ipynb                    # Milestone 3: modelling
├── E2E_Pipeline_Architecture.png          # Architecture diagram
├── requirements.txt
├── DATA_CARD.md
├── metadata.json
└── README.md
File	Purpose
MOA_E2E_Pipeline.ipynb	Runs the four gated stages (acquire, validate, transform, split and publish) and writes the published data. Also writes moa_pipeline.py when run.
20122703_Sprint2_EDA_v2.ipynb	Reads the published data, checks it against the contract, and explores stationarity, correlations and repossessions.
MOA_Modelling.ipynb	Compares, tunes and tests the models, tracks experiments in MLflow, and produces the error analysis, early-warning results, model card and run manifest.
20122703_Sprint1_Trendforecast.ipynb	The earlier data-preparation notebook from Milestone 1. It is superseded by the pipeline and is kept for history.

Add the exact filenames above to the repository if any differ from what is committed.

5. Architecture

E2E pipeline architecture

Data passes through four stages, and each stage ends with a gate that must be passed before the next one begins.

Acquire: captures the raw file unchanged, with a SHA-256 hash and data vintage.
Validate: row-level rules in Apache Beam, with rejected rows sent to a quarantine store, plus dataset-level rules.
Transform: maps dates to quarters, checks completeness, and builds the lag, share and growth features and the next-quarter growth target.
Split and publish: assigns splits by target quarter, builds the cross-validation folds from the training split only, and writes Parquet files, contract.json, metadata.json and a data card.

There are three stores: a raw store (Cloud Storage), a queryable store (BigQuery, replaced and never appended to), and a published store (Parquet splits in Cloud Storage). The EDA and modelling notebooks check every file against contract.json before using it.

The splits are by target quarter: train up to 2020Q4, development up to 2022Q4, test up to 2024Q4, and new data from 2025Q1.

6. Technologies and Libraries
Language: Python
Environment: Google Colab
Cloud: Google Cloud Storage and BigQuery
Main libraries: numpy, pandas, scipy, matplotlib, seaborn, statsmodels, scikit-learn, optuna, mlflow, apache-beam, pyarrow, gcsfs, google-cloud-storage, google-cloud-bigquery, psutil, pytest

The full list is in requirements.txt. Versions are not pinned. The modelling notebook writes the Python and library versions it used to its run manifest.

7. Installation and Setup
Open Google Colab.
Upload the notebooks from this repository, or open them from GitHub.
Each notebook installs what it needs in its first cells (for example %pip install -q optuna mlflow ...). To work outside Colab, run pip install -r requirements.txt.
To upload to Google Cloud, you need a project with a Cloud Storage bucket and a BigQuery dataset. The notebooks are set up for:
Setting	Value
Project	mortgages-forecasting-trends
Bucket	mortgage_irish_forecast_trends
BigQuery dataset	mortgage_arrears
Location	EU

Change these in the configuration cell if you use your own project.

8. How to Run the Project End to End

Run the notebooks in the order below. Each notebook should be run from the top, with the cells executed in order.

Step 1: Pipeline (MOA_E2E_Pipeline.ipynb)
Open the notebook in Colab and run the setup and helper cells (Parts 0a to 1). Part 1 writes moa_pipeline.py.
In Part 2 (Configuration), set the two switches. This is the only cell you need to edit.
Run type	use_sample_data	use_gcp	Result
Dry run (default)	True	False	Fake data, nothing uploaded. Files stay in work/ and disappear with the session.
Real run	False	True	Real CBI data, published to the bucket and BigQuery.
Run Part 3 (tests) to confirm the gates work, then Parts 4 to 7 (the four stages), then Part 8 (consumer contract check and reconciliation).
Check the printed output. A real run should say REAL RUN, and the publish log should include gcs. If the log says NOT UPLOADED, use_gcp was still False.
Part 9 runs the whole pipeline in one call, as an alternative to running the stages one by one.

Output: raw file, validated and quarantined rows, BigQuery tables and views, and the published Parquet splits with contract.json, metadata.json and the data card.

Step 2: Exploratory analysis (20122703_Sprint2_EDA_v2.ipynb)
Run all cells from the top. The notebook first checks the published files against the contract.
Key outputs: stationarity tests (cell E7), correlations, and the repossession exploration (cells E13 onwards).
Step 3: Modelling (MOA_Modelling.ipynb)
Run the setup cells (Parts 0a and 0), then check the configuration cell (Part 1). The data source is set to gcs with the bucket above. Change data_source to local to read from work/publish/sharded instead.
Test set lock: run_test is False by default. In this state, the test and new-data splits are never scored, and the notebook works on train and development data only. Set it to True only for the final run, when you are ready to score the test split once.
Run Parts 2 to 7 in order: model module, loading the splits with the contract check, model selection, tuning with MLflow (120 trials), analysis and compute evidence.
With run_test = True, run Part 8 (single test evaluation) and Parts 9 and 10 (error analysis, early warning and next-quarter forecast).
Run Part 11 (model card) and Part 12 (reproducibility check and run manifest).

Output: written to modelling_out/, including the model card (MODEL_CARD.md), the run manifest, the pinned package list and the figures. The MLflow experiment is named moa-arrears-forecast.

Quick reference
text
1. MOA_E2E_Pipeline.ipynb            -> use_sample_data=False, use_gcp=True
2. 20122703_Sprint2_EDA_v2.ipynb     -> run all cells
3. MOA_Modelling.ipynb               -> run_test=False while developing,
                                        run_test=True once, for the final run
9. Outputs
Notebook	Main outputs
Pipeline	Raw file with hash, quarantine store, BigQuery tables and views, Parquet splits, contract.json, metadata.json, data card
EDA	Stationarity tests, correlation analysis, repossession exploration
Modelling	Model comparison tables, tuning results, MLflow runs, test result with interval, error analysis, early-warning scorecard, next-quarter forecast, model card, run manifest
10. Reproducibility

To reproduce the analysis:

Use the notebooks and the data release recorded in metadata.json.
Run the pipeline notebook, then the EDA and modelling notebooks, in the order above.
Keep the configuration unchanged. The modelling notebook uses seed 42, 30 Optuna trials per family and feature version v1.
Confirm that the raw file hash matches the one recorded in the manifest.
Compare the regenerated manifest and test result with the originals.

Exact tuned scores can differ slightly across library versions or hardware, which is why the versions are recorded in the run manifest.

11. Key Findings

These come from the completed notebook runs.

Growth is the right target. Account levels are non-stationary (ADF p = 0.78 for BTL and 0.96 for PDH), while quarterly growth is stationary, so the models forecast growth and convert it back to account counts.
Ridge regression with pooled scope was selected. All four tuned families scored within 0.003 of each other on the selection score (0.128 to 0.131), far inside the 0.02 tolerance, so the simplest model was chosen.
The model beats persistence on the test split. Test relative MAE was 0.100 (95 per cent interval 0.078 to 0.124), which is 33 accounts of error against 390 for persistence. On the out-of-time 2025 quarters it was 0.145.
Errors are larger for BTL than for PDH (0.126 against 0.118 in the backtest), and forecasts are compressed toward the average, so the largest declines are underestimated.
The turning-point behaviour is untested. Every quarter in the backtest was a falling quarter, so the model has never been evaluated on a rise in arrears.
Repossession is exploratory only. The file contains one repossession series (properties taken into possession) and no legal-proceedings series, so the link between legal action and repossession could not be examined.
12. Limitations
The data is small (66 training rows) and covers essentially one macro cycle, so intervals are wide and choices between close models are uncertain.
The statistics are aggregate and carry no information about individual borrowers. Loan-book sales between banks and non-banks move counts without changing underlying arrears.
The models use only past arrears and not external economic drivers, which limits how well they can anticipate turning points.
The early-warning layer has few held-out upward episodes to validate against.
Changes in definitions, reporting practices or data releases could affect comparisons over time.
The analysis is a monitoring aid and should not be treated as a borrower-level risk decision.
13. Responsible Use of AI

Generative AI (Claude) was used as an assistance tool during the project for writing and revising code in the pipeline, exploratory and modelling notebooks, debugging, suggesting modelling options and drafting and editing the report.

AI suggestions were reviewed against the dataset, code execution and the project's objectives before use. The author ran the notebooks, and remains responsible for the submitted code, analysis, interpretations and conclusions.

14. Data and Usage Notes

The dataset is attributed to the Central Bank of Ireland and is made available through data.gov.ie. Consult the original dataset page for its current licence, attribution requirements and any conditions on reuse. Do not include confidential or personal data in the repository.

Project Repository

Data-Handling-Infrastructure-AI on GitHub