def format_ohlcv_table(df):
    df = df.rename(columns={
        "time": "Ngày",
        "open": "Mở cửa",
        "high": "Cao nhất",
        "low": "Thấp nhất",
        "close": "Đóng cửa",
        "volume": "Khối lượng"
    })

    for col in ["Mở cửa", "Cao nhất", "Thấp nhất", "Đóng cửa", "Khối lượng"]:
        df[col] = df[col].apply(lambda x: f"{int(x):,}")

    return df
