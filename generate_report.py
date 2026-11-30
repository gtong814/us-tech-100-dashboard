from datetime import datetime
from zoneinfo import ZoneInfo
import pandas as pd
import plotly.express as px
import yfinance as yf

# 美股科技及納斯達克 100 核心成分股名單（可按需要自行增減）
TICKERS = [
    "AAPL", "MSFT", "NVDA", "AMZN", "META", "GOOGL", "GOOG", "AVGO", "TSLA",
    "AMD", "NFLX", "ADBE", "CRM", "QCOM", "INTC", "CSCO", "TXN", "INTU",
    "AMAT", "MU", "LRCX", "KLAC", "ADI", "MRVL", "NXPI", "ON", "MCHP",
    "PANW", "CRWD", "FTNT", "ZS", "SNPS", "CDNS", "PLTR", "APP", "ORCL",
    "NOW", "WDAY", "TEAM", "DDOG", "MDB", "SNOW", "ABNB", "UBER", "BKNG",
    "MELI", "PYPL", "ADP", "PAYX", "CTAS", "ASML", "ARM", "SMCI", "CEG"
]


def main():
    raw = yf.download(
        TICKERS,
        period="3mo",
        group_by="column",
        auto_adjust=True,
        progress=False,
    )
    close = raw["Close"].dropna(axis=1, how="all").dropna(how="all")
    latest_dt = close.index[-1].strftime("%d/%m/%Y")

    rows = []
    for ticker in close.columns:
        s = close[ticker].dropna()
        if len(s) < 2:
            continue
        last_val = float(s.iloc[-1])
        prev_val = float(s.iloc[-2])
        first_val = float(s.iloc[0])
        rows.append({
            "Ticker": ticker,
            "Close": round(last_val, 2),
            "1D (%)": round((last_val / prev_val - 1) * 100, 2),
            "3M (%)": round((last_val / first_val - 1) * 100, 2),
        })

    df = pd.DataFrame(rows).sort_values("1D (%)", ascending=False).reset_index(drop=True)

    up_count = int((df["1D (%)"] > 0).sum())
    down_count = int((df["1D (%)"] < 0).sum())
    flat_count = int((df["1D (%)"] == 0).sum())
    avg_1d = float(df["1D (%)"].mean())
    avg_color = "#26a69a" if avg_1d > 0 else ("#ef5350" if avg_1d < 0 else "#cccccc")

    fig = px.bar(
        df,
        x="Ticker",
        y="1D (%)",
        color="1D (%)",
        color_continuous_scale=["#ef5350", "#9e9e9e", "#26a69a"],
        color_continuous_midpoint=0,
        title=f"US Tech Stocks — 1D Performance ({latest_dt})",
    )
    fig.update_layout(
        template="plotly_dark",
        height=440,
        margin=dict(l=30, r=30, t=55, b=40),
        xaxis_tickangle=-45,
    )
    chart_html = fig.to_html(full_html=False, include_plotlyjs="cdn")

    rows_html = []
    for idx, row in df.iterrows():
        c_1d = "#26a69a" if row["1D (%)"] > 0 else ("#ef5350" if row["1D (%)"] < 0 else "#cccccc")
        c_3m = "#26a69a" if row["3M (%)"] > 0 else ("#ef5350" if row["3M (%)"] < 0 else "#cccccc")
        rows_html.append(
            f"<tr>"
            f"<td>{idx + 1}</td>"
            f"<td><strong>{row['Ticker']}</strong></td>"
            f"<td>${row['Close']:.2f}</td>"
            f"<td style='color:{c_1d};font-weight:bold;'>{row['1D (%)']:+.2f}%</td>"
            f"<td style='color:{c_3m};font-weight:bold;'>{row['3M (%)']:+.2f}%</td>"
            f"</tr>"
        )
    table_body = "\n".join(rows_html)
    updated_hk = datetime.now(ZoneInfo("Asia/Hong_Kong")).strftime("%Y-%m-%d %H:%M HKT")

    html = f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>US Tech 100 ({latest_dt})</title>
  <style>
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background: #121212;
      color: #e0e0e0;
      max-width: 1150px;
      margin: 0 auto;
      padding: 20px;
    }}
    h1 {{ margin-bottom: 6px; }}
    .meta {{ color: #9e9e9e; font-size: 0.9rem; margin-bottom: 18px; }}
    .summary {{
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      margin-bottom: 20px;
    }}
    .card {{
      background: #1e1e1e;
      border: 1px solid #2e2e2e;
      border-radius: 8px;
      padding: 12px 18px;
      min-width: 140px;
    }}
    .card-label {{ font-size: 0.8rem; color: #9e9e9e; margin-bottom: 4px; }}
    .card-val {{ font-size: 1.2rem; font-weight: bold; }}
    table {{
      width: 100%;
      border-collapse: collapse;
      margin-top: 20px;
      background: #1e1e1e;
    }}
    th, td {{
      padding: 10px 12px;
      border-bottom: 1px solid #2e2e2e;
      text-align: right;
    }}
    th:nth-child(1), td:nth-child(1),
    th:nth-child(2), td:nth-child(2) {{ text-align: left; }}
    th {{ background: #252525; color: #ffffff; position: sticky; top: 0; }}
    tr:hover {{ background: #262626; }}
  </style>
</head>
<body>
  <h1>US Tech 100 表現追蹤</h1>
  <div class="meta">美股數據日期：{latest_dt} ｜ 系統更新時間：{updated_hk}</div>

  <div class="summary">
    <div class="card">
      <div class="card-label">成分股數目</div>
      <div class="card-val">{len(df)} 隻</div>
    </div>
    <div class="card">
      <div class="card-label">上升 / 下跌 / 平盤</div>
      <div class="card-val">
        <span style="color:#26a69a;">{up_count}</span> /
        <span style="color:#ef5350;">{down_count}</span> /
        <span>{flat_count}</span>
      </div>
    </div>
    <div class="card">
      <div class="card-label">平均單日變動</div>
      <div class="card-val" style="color:{avg_color};">{avg_1d:+.2f}%</div>
    </div>
  </div>

  {chart_html}

  <table>
    <thead>
      <tr>
        <th>#</th>
        <th>Ticker</th>
        <th>Close</th>
        <th>1D (%)</th>
        <th>3M (%)</th>
      </tr>
    </thead>
    <tbody>
      {table_body}
    </tbody>
  </table>
</body>
</html>"""

    for filename in ("us_tech_100.html", "index.html"):
        with open(filename, "w", encoding="utf-8") as f:
            f.write(html)


if __name__ == "__main__":
    main()
