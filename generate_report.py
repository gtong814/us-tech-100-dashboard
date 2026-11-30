from datetime import datetime
from zoneinfo import ZoneInfo
import pandas as pd
import plotly.express as px
import yfinance as yf

# 美股科技股代表名單（可自行增減代號）
TICKERS = [
    "AAPL", "MSFT", "NVDA", "AMZN", "META", "GOOGL", "AVGO", "TSLA",
    "AMD", "NFLX", "ADBE", "CRM", "QCOM", "INTC", "CSCO", "TXN",
    "AMAT", "MU", "LRCX", "KLAC", "PANW", "CRWD", "SNPS", "CDNS", "PLTR"
]

def main():
    raw = yf.download(TICKERS, period="3mo", group_by="column", auto_adjust=True, progress=False)
    close = raw["Close"].dropna(how="all")

    latest_dt = close.index[-1].strftime("%d/%m/%Y")
    prev_close = close.iloc[-2]
    last_close = close.iloc[-1]
    first_close = close.iloc[0]

    df = pd.DataFrame({
        "Ticker": close.columns,
        "Close": last_close.round(2).values,
        "1D (%)": ((last_close / prev_close - 1) * 100).round(2).values,
        "3M (%)": ((last_close / first_close - 1) * 100).round(2).values,
    }).sort_values("1D (%)", ascending=False)

    fig = px.bar(
        df,
        x="Ticker",
        y="1D (%)",
        color="1D (%)",
        color_continuous_scale=["#ef5350", "#9e9e9e", "#26a69a"],
        color_continuous_midpoint=0,
        title=f"US Tech Stocks — 1D Performance ({latest_dt})",
    )
    fig.update_layout(template="plotly_dark", height=420, margin=dict(l=30, r=30, t=50, b=30))
    chart_html = fig.to_html(full_html=False, include_plotlyjs="cdn")

    rows_html = []
    for _, row in df.iterrows():
        c_1d = "#26a69a" if row["1D (%)"] > 0 else ("#ef5350" if row["1D (%)"] < 0 else "#cccccc")
        c_3m = "#26a69a" if row["3M (%)"] > 0 else ("#ef5350" if row["3M (%)"] < 0 else "#cccccc")
        rows_html.append(
            f"<tr>"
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
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background: #121212; color: #e0e0e0; max-width: 1100px; margin: 0 auto; padding: 20px; }}
    h1 {{ margin-bottom: 4px; }}
    .meta {{ color: #9e9e9e; font-size: 0.9rem; margin-bottom: 20px; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 20px; background: #1e1e1e; }}
    th, td {{ padding: 10px 12px; border-bottom: 1px solid #333; text-align: right; }}
    th:first-child, td:first-child {{ text-align: left; }}
    th {{ background: #252525; color: #ffffff; }}
  </style>
</head>
<body>
  <h1>US Tech 100 表現追蹤</h1>
  <div class="meta">美股數據日期：{latest_dt} ｜ 系統更新時間：{updated_hk}</div>
  {chart_html}
  <table>
    <thead>
      <tr><th>Ticker</th><th>Close</th><th>1D (%)</th><th>3M (%)</th></tr>
    </thead>
    <tbody>
      {table_body}
    </tbody>
  </table>
</body>
</html>"""

    with open("us_tech_100.html", "w", encoding="utf-8") as f:
        f.write(html)

if __name__ == "__main__":
    main()
