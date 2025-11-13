import re

from vnstock import Listing

def load_valid_tickers():
    df = Listing(source="VCI").all_symbols()

    # Tìm cột chứa mã (3–5 ký tự)
    possible_cols = ["ticker", "symbol", "TICKER", "SYMBOL"]
    col = None

    for c in possible_cols:
        if c in df.columns:
            col = c
            break

    if col is None:
        # fallback: tự tìm cột có 90% giá trị là mã chứng khoán
        for c in df.columns:
            if df[c].astype(str).str.match(r"^[A-Z]{3,5}$").mean() > 0.5:
                col = c
                break

    if col is None:
        raise ValueError("Không tìm được cột chứa ticker trong all_symbols()")

    return set(df[col].astype(str).str.upper().unique())


VALID_TICKERS = load_valid_tickers()

def extract_ticker(text: str):
    text = text.upper()
    candidates = re.findall(r"\b[A-Z]{3,5}\b", text)

    # Lọc đúng mã chứng khoán thật
    tickers = [c for c in candidates if c in VALID_TICKERS]

    if not tickers:
        return None

    return tickers[0]  # trả về mã đầu tiên trong câu


# --- Window SMA/RSI ---
def extract_window(text):
    m = re.search(r"(SMA|RSI)\s*(\d{1,3})", text.upper())
    return int(m.group(2)) if m else None


# --- Interval (timeframe) ---
def extract_interval(text):
    text = text.lower()
    if "1m" in text or "1 phút" in text: return "1m"
    if "5m" in text: return "5m"
    if "15m" in text: return "15m"
    if "30m" in text: return "30m"
    if "1h" in text: return "1H"
    if "1w" in text or "1 tuần" in text: return "1W"
    if "1m" in text or "1 tháng" in text: return "1M"
    return "1D"  # mặc định daily


# --- Query "10 ngày", "1 tuần", "2 tháng" ---
def extract_relative_days(text):
    t = text.lower()
    if "ngày" in t:
        m = re.search(r"(\d+)\s*ngày", t)
        if m:
            return int(m.group(1))
    if "tuần" in t:
        m = re.search(r"(\d+)\s*tuần", t)
        if m:
            return int(m.group(1)) * 7
    if "tháng" in t:
        m = re.search(r"(\d+)\s*tháng", t)
        if m:
            return int(m.group(1)) * 30
    return None


# --- Query "từ YYYY-mm-dd đến YYYY-mm-dd" ---
def extract_start_end(text):
    m = re.search(r"từ\s*(\d{4}-\d{2}-\d{2})\s*đến\s*(\d{4}-\d{2}-\d{2})", text.lower())
    if m:
        return m.group(1), m.group(2)
    return None, None
