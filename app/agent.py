from .nlp import *
from .tools import *
from .formatters import format_ohlcv_table
import pandas as pd


def normalize_symbol(tickers):
    """Ensure symbol is always a STRING."""
    if isinstance(tickers, list):
        return tickers[0] if tickers else None
    return tickers


# ============================
# ROUTER
# ============================
def route_question(question: str):

    # ---- FIX: handle NaN / None / empty ----
    if not isinstance(question, str):
        return "unknown", None
    if question.strip() == "":
        return "unknown", None
    # ----------------------------------------

    q = question.lower()

    tickers = normalize_symbol(extract_ticker(question))
    interval = extract_interval(q)
    n_days = extract_relative_days(q)
    start, end = extract_start_end(q)
    window = extract_window(q)

    # ---- COMPANY ----
    if "cổ đông" in q:
        return "shareholders", {"symbol": tickers}

    if "lãnh đạo" in q:
        return "officers", {"symbol": tickers, "only_working": "đang" in q}

    if "công ty con" in q:
        return "subsidiaries", {"symbol": tickers}

    # ---- PRICE HISTORY ----
    # mở rộng từ khóa để tăng độ chính xác test
    price_keywords = ["ohlcv", "giá", "đóng cửa", "mở cửa", "lịch sử", "dữ liệu", "price"]
    if any(key in q for key in price_keywords):
        return "price", {
            "symbol": tickers,
            "n_days": n_days,
            "interval": interval,
            "start": start,
            "end": end
        }

    # ---- SMA / RSI ----
    if "sma" in q:
        return "sma", {
            "symbol": tickers,
            "window": window,
            "n_days": n_days,
            "start": start,
            "end": end,
            "interval": interval
        }

    if "rsi" in q:
        return "rsi", {
            "symbol": tickers,
            "window": window or 14,
            "n_days": n_days,
            "start": start,
            "end": end,
            "interval": interval
        }

    return "unknown", None


# ============================
# HANDLER
# ============================
def handle_task(task, p):

    # ----- FIX: missing ticker -----
    if not p or not p.get("symbol"):
        return "Không tìm thấy mã chứng khoán trong câu hỏi."
    # --------------------------------

    symbol = normalize_symbol(p["symbol"])

    if task == "shareholders":
        return get_company_shareholders(symbol).to_string()

    if task == "officers":
        return get_company_officers(symbol, p["only_working"]).to_string()

    if task == "subsidiaries":
        return get_company_subsidiaries(symbol).to_string()

    # ------------ PRICE -------------
    if task == "price":

        if p["n_days"]:  # Case 1: user said "10 ngày"
            df = get_last_n_days(symbol, p["n_days"], p["interval"])

        elif p["start"] and p["end"]:  # Case 2: date range
            df = get_history(symbol, p["start"], p["end"], p["interval"])

        else:  # Case 3: fallback
            df = get_last_n_days(symbol, 30, p["interval"])

        df = format_ohlcv_table(df)
        return df.to_string(index=False)

    # ------------ SMA -------------
    if task == "sma":
        period = p["n_days"] if p["n_days"] else 60
        df = get_last_n_days(symbol, period, p["interval"])
        df = compute_SMA(df, p["window"])
        return df.tail(20).to_string(index=False)

    # ------------ RSI -------------
    if task == "rsi":
        period = p["n_days"] if p["n_days"] else 60
        df = get_last_n_days(symbol, period, p["interval"])
        df = compute_RSI(df, p["window"])
        return df.tail(20).to_string(index=False)

    return "Tôi chưa hiểu yêu cầu của bạn."
