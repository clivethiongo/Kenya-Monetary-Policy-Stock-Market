# Kenya Monetary Policy & Stock Market Analysis

An econometric analysis of how Kenya's Central Bank Rate (CBR), 91-day Treasury Bill rates, and inflation relate to the Nairobi Securities Exchange All-Share Index (NASI).

## Research Question

Do changes in monetary policy and inflation explain changes in NASI returns?

## Data

- NASI daily market observations: January 2008–December 2025
- CBR observations from the Central Bank of Kenya
- 91-day Treasury Bill rates
- Kenya CPI inflation rates
- Macroeconomic observations are carried forward to trading days with `merge_asof`

The data pipeline is for analytical research and should not be interpreted as a live market or policy feed.

## Project Workflow

1. Load the NASI and macroeconomic dataset.
2. Clean duplicate and missing observations.
3. Calculate daily logarithmic NASI returns and policy changes.
4. Compute descriptive statistics and correlations.
5. Test variables for stationarity using ADF and KPSS tests.
6. Estimate OLS models with HAC (Newey–West) standard errors.
7. Export reproducible tables and figures.

## Run the Project

```powershell
pip install -r requirements.txt
python -m src.analysis
```

The primary generated analysis dataset is `data/processed/nasi_analysis.csv`.

## Results

- NASI prices and macroeconomic level variables are generally non-stationary; daily NASI log returns and policy changes are stationary.
- The rates-level model does not explain NASI returns significantly.
- In the policy-change model, 91-day T-Bill changes are negatively associated with NASI returns (`p = 0.00051`).
- Inflation changes are positively associated with NASI returns in the model (`p = 0.000036`), but this association should not automatically be interpreted as causal.
- The policy-change model has $R^2 \approx 0.0222$ and should be treated as exploratory rather than predictive.

See `outputs/tables/` for full results and `outputs/figures/` for visualizations.

## Project Structure

```text
src/pipeline.py       Reproducible data preparation
src/analysis.py       Stationarity tests, regressions, tables, and figures
notebooks/            Original collection and exploratory notebook
data/                 Raw and processed datasets
data/processed/       Analysis-ready datasets
outputs/tables/       CSV analysis results
outputs/figures/      PNG charts
```

## Limitations

- Macroeconomic series are sparse and historically hand-curated, then forward-filled.
- Daily policy changes can reflect announcement-day structure or coincident market movements.
- OLS does not establish causality and omits other relevant market, FX, earnings, and global variables.
- CSV parsing and source updates should be checked before reuse for publication.
