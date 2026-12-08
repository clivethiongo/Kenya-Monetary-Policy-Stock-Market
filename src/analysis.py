from pathlib import Path
import warnings

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import statsmodels.api as sm
from statsmodels.tsa.stattools import adfuller, kpss

try:
    from .pipeline import build_analysis_dataset
except ImportError:
    from pipeline import build_analysis_dataset

ROOT = Path(__file__).resolve().parents[1]
TABLE_DIR = ROOT / "outputs" / "tables"
FIG_DIR = ROOT / "outputs" / "figures"

sns.set_theme(style="whitegrid")
warnings.filterwarnings("ignore", category=UserWarning)


def stationarity_tests(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for col in ["Price", "NASI_Return", "CBR_Rate", "CBR_Change", "TBill_91D", "Inflation_Rate"]:
        series = df[col].dropna()
        adf = adfuller(series, autolag="AIC")
        kpss_result = kpss(series, regression="c", nlags="auto")
        rows.append({
            "Variable": col,
            "Observations": len(series),
            "ADF_Statistic": adf[0],
            "ADF_P_Value": adf[1],
            "ADF_Stationary_5pct": adf[1] < 0.05,
            "KPSS_Statistic": kpss_result[0],
            "KPSS_P_Value": kpss_result[1],
            "KPSS_Stationary_5pct": kpss_result[1] >= 0.05,
        })
    return pd.DataFrame(rows)


def ols_models(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    model_df = df[["NASI_Return", "CBR_Rate", "TBill_91D", "Inflation_Rate"]].dropna()
    model_df["CBR_Change"] = df.loc[model_df.index, "CBR_Change"]
    model_df["TBill_Change"] = df.loc[model_df.index, "TBill_Change"]
    model_df["Inflation_Change"] = df.loc[model_df.index, "Inflation_Change"]

    specs = {
        "Rates levels": ["CBR_Rate", "TBill_91D", "Inflation_Rate"],
        "Policy changes": ["CBR_Change", "TBill_Change", "Inflation_Change"],
    }
    summary_rows = []
    fitted = {}
    for name, predictors in specs.items():
        estimation = model_df[["NASI_Return"] + predictors].dropna()
        X = sm.add_constant(estimation[predictors])
        y = estimation["NASI_Return"]
        result = sm.OLS(y, X).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
        fitted[name] = result
        for term in result.params.index:
            summary_rows.append({
                "Model": name,
                "Term": term,
                "Coefficient": result.params[term],
                "Std_Error_HAC": result.bse[term],
                "P_Value_HAC": result.pvalues[term],
                "Observations": int(result.nobs),
                "R_Squared": result.rsquared,
                "Adj_R_Squared": result.rsquared_adj,
            })
    return pd.DataFrame(summary_rows), fitted


def descriptive_table(df: pd.DataFrame) -> pd.DataFrame:
    cols = ["Price", "NASI_Return", "CBR_Rate", "CBR_Change", "TBill_91D", "Inflation_Rate"]
    result = df[cols].describe().T
    result["skewness"] = df[cols].skew()
    result["kurtosis"] = df[cols].kurtosis()
    return result.reset_index(names="Variable")


def make_figures(df: pd.DataFrame) -> None:
    fig, axes = plt.subplots(4, 1, figsize=(14, 13), sharex=True)
    series = [
        ("Price", "NASI Price", "Index points"),
        ("CBR_Rate", "Central Bank Rate", "Percent"),
        ("TBill_91D", "91-Day Treasury Bill Rate", "Percent"),
        ("Inflation_Rate", "Kenya Inflation", "Percent"),
    ]
    colors = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728"]
    for ax, (col, title, ylabel), color in zip(axes, series, colors):
        ax.plot(df["Date"], df[col], color=color, linewidth=1.4)
        ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
        ax.set_ylabel(ylabel)
        ax.grid(alpha=0.25)
    axes[-1].set_xlabel("Date")
    fig.suptitle("Kenya Monetary Policy and NASI Trends", fontsize=16, fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "nasi_macro_trends.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    numeric = df[["Price", "NASI_Return", "CBR_Rate", "CBR_Change", "TBill_91D", "Inflation_Rate"]]
    corr = numeric.corr()
    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0, square=True, ax=ax)
    ax.set_title("Correlation Matrix")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "correlation_heatmap.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    df["NASI_Return"].dropna().hist(ax=axes[0], bins=60, color="#4c78a8", edgecolor="white")
    axes[0].set(title="Distribution of Daily NASI Log Returns", xlabel="Log return (%)", ylabel="Frequency")
    sm.qqplot(df["NASI_Return"].dropna(), line="45", ax=axes[1])
    axes[1].set_title("Q-Q Plot of Daily NASI Log Returns")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "returns_distribution.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    df = build_analysis_dataset()
    descriptive_table(df).to_csv(TABLE_DIR / "descriptive_statistics.csv", index=False)
    stationarity_tests(df).to_csv(TABLE_DIR / "stationarity_tests.csv", index=False)

    regression, _ = ols_models(df)
    regression.to_csv(TABLE_DIR / "regression_results.csv", index=False)

    corr = df[["NASI_Return", "CBR_Rate", "CBR_Change", "TBill_91D", "Inflation_Rate"]].corr()
    corr.to_csv(TABLE_DIR / "correlation_matrix.csv")

    make_figures(df)

    print(f"Analyzed {len(df)} observations from {df['Date'].min().date()} to {df['Date'].max().date()}")
    print("Generated files in outputs/tables and outputs/figures")


if __name__ == "__main__":
    main()
