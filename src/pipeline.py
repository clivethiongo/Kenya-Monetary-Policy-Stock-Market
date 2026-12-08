from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RAW_FILE = ROOT / "notebooks" / "data" / "raw" / "nasi_2008_2025.csv"
MERGED_FILE = ROOT / "notebooks" / "data" / "processed" / "nasi_with_macro_final.csv"
PROCESSED_FILE = ROOT / "data" / "processed" / "nasi_analysis.csv"


def load_data() -> pd.DataFrame:
    if MERGED_FILE.exists():
        df = pd.read_csv(MERGED_FILE)
    else:
        df = pd.read_csv(RAW_FILE)
    df["Date"] = pd.to_datetime(df["Date"], format="mixed", dayfirst=True, errors="coerce")
    df = df.dropna(subset=["Date"]).sort_values("Date").reset_index(drop=True)

    required = {"Date", "Day price", "CBR_Rate", "TBill_91D", "Inflation_Rate"}
    missing = required.difference(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    df = df.rename(columns={"Day price": "Price"})
    for col in ["Price", "CBR_Rate", "TBill_91D", "Inflation_Rate"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=["Price", "CBR_Rate", "TBill_91D", "Inflation_Rate"])
    df = df.drop_duplicates(subset="Date", keep="last")

    df["NASI_Return"] = np.log(df["Price"] / df["Price"].shift(1)) * 100
    df["CBR_Change"] = df["CBR_Rate"] - df["CBR_Rate"].shift(1)
    df["TBill_Change"] = df["TBill_91D"] - df["TBill_91D"].shift(1)
    df["Inflation_Change"] = df["Inflation_Rate"] - df["Inflation_Rate"].shift(1)

    df["Macro_Adj_Price"] = df["Price"] / (
        (1 + df["Inflation_Rate"] / 100)
        * (1 + df["CBR_Rate"] / 100)
        * (1 + df["TBill_91D"] / 100)
    )
    df["Month"] = df["Date"].dt.to_period("M").astype(str)
    df["Year"] = df["Date"].dt.year
    return df


def build_analysis_dataset() -> pd.DataFrame:
    df = load_data()
    PROCESSED_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(PROCESSED_FILE, index=False)
    return df


if __name__ == "__main__":
    result = build_analysis_dataset()
    print(f"Saved {len(result)} rows to {PROCESSED_FILE}")
