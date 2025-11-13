import pandas as pd
from datetime import datetime, timedelta
from vnstock import Company, Quote, Trading


# ------------------------
# SAFETY: CLEAN SYMBOL
# ------------------------
def clean_symbol(symbol):
    if symbol is None:
        raise ValueError("Symbol is None (ticker not detected).")

    return str(symbol).upper().strip().replace("?", "").replace(".", "")


# ------------------------
# COMPANY INFORMATION
# ------------------------
def get_company_shareholders(symbol):
    symbol = clean_symbol(symbol)
    return Company(symbol=symbol, source="TCBS").shareholders()


def get_company_officers(symbol, only_working=True):
    symbol = clean_symbol(symbol)
    filter_by = "working" if only_working else "all"
    return Company(symbol=symbol, source="TCBS").officers(filter_by=filter_by)


def get_company_subsidiaries(symbol):
    symbol = clean_symbol(symbol)
    return Company(symbol=symbol, source="TCBS").subsidiaries()


# ------------------------
# PRICE HISTORY
# ------------------------
def get_history(symbol, start, end, interval="1D"):
    symbol = clean_symbol(symbol)

    # FALLBACK nếu start hoặc end bị thiếu
    if start is None or end is None:
        end = datetime.now().strftime("%Y-%m-%d")
        start = (datetime.now() - timedelta(days=60)).strftime("%Y-%m-%d")

    print(f"[DEBUG] Get history {symbol}: {start} → {end} ({interval})")

    q = Quote(symbol=symbol, source="VCI")
    df = q.history(start=start, end=end, interval=interval)
    df["time"] = pd.to_datetime(df["time"]).dt.strftime("%Y-%m-%d %H:%M")
    return df


def get_last_n_days(symbol, n, interval="1D"):
    symbol = clean_symbol(symbol)

    if n is None:        # fallback default
        n = 30

    end = datetime.now().strftime("%Y-%m-%d")
    start = (datetime.now() - timedelta(days=n)).strftime("%Y-%m-%d")

    print(f"[DEBUG] Get last {n} days of {symbol}")

    return get_history(symbol, start, end, interval)


# ------------------------
# TECHNICAL INDICATORS
# ------------------------
def compute_SMA(df, window):
    df[f"SMA{window}"] = df["close"].rolling(window).mean()
    return df


def compute_RSI(df, window=14):
    delta = df["close"].diff()
    gain = delta.where(delta > 0, 0).rolling(window).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window).mean()
    rs = gain / loss
    df[f"RSI{window}"] = 100 - (100 / (1 + rs))
    return df


# ------------------------
# PRICE BOARD (Realtime)
# ------------------------
def get_price_board(symbols_list):
    symbols = [clean_symbol(s) for s in symbols_list]
    tr = Trading(source="VCI")
    return tr.price_board(symbols_list=symbols)
