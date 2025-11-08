import datetime
import io
from typing import List, Dict, Any

import pandas as pd
import streamlit as st


# Hardcoded stock prices
STOCK_PRICES = {
	"AAPL": 180,
	"TSLA": 250,
	"MSFT": 420,
	"GOOGL": 155,
	"AMZN": 170,
	"NVDA": 480,
	"META": 320,
	"NFLX": 600,
}


def _format_qty(quantity: float) -> str:
	if abs(quantity - int(quantity)) < 1e-9:
		return str(int(quantity))
	return f"{quantity:.4f}"


def _ensure_state() -> None:
	if "rows" not in st.session_state:
		st.session_state.rows = []  # type: List[Dict[str, Any]]


def _add_row(symbol: str, quantity: float) -> None:
	price = float(STOCK_PRICES[symbol])
	value = price * float(quantity)
	st.session_state.rows.append(
		{
			"Symbol": symbol,
			"Quantity": _format_qty(float(quantity)),
			"Price ($)": f"{price:,.2f}",
			"Value ($)": f"{value:,.2f}",
		}
	)


def _build_dataframe() -> pd.DataFrame:
	if not st.session_state.rows:
		return pd.DataFrame(columns=["Symbol", "Quantity", "Price ($)", "Value ($)"])
	return pd.DataFrame(st.session_state.rows)


def _compute_total(df: pd.DataFrame) -> float:
	if df.empty:
		return 0.0
	values = (
		df["Value ($)"].astype(str).str.replace(",", "", regex=False).astype(float)
	)
	return float(values.sum())


def _build_txt(df: pd.DataFrame, total: float) -> str:
	buf = io.StringIO()
	buf.write("Stock Portfolio Summary\n")
	buf.write(f"Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
	buf.write(f"{'Symbol':<10}{'Quantity':>12}{'Price ($)':>14}{'Value ($)':>16}\n")
	buf.write("-" * 54 + "\n")
	for _, row in df.iterrows():
		buf.write(
			f"{row['Symbol']:<10}{row['Quantity']:>12}{row['Price ($)']:>14}{row['Value ($)']:>16}\n"
		)
	buf.write("\n")
	buf.write(f"Total: ${total:,.2f}\n")
	return buf.getvalue()


def main() -> None:
	st.set_page_config(page_title="Stock Portfolio Tracker", page_icon="📈", layout="wide")
	_ensure_state()

	st.title("📈 Stock Portfolio Tracker")
	st.caption("Enter holdings, use hardcoded prices, and export your portfolio.")

	with st.container():
		col1, col2, col3, col4 = st.columns([2, 1.2, 1, 1.2])
		with col1:
			symbol = st.selectbox("Symbol", options=sorted(STOCK_PRICES.keys()), index=0)
		with col2:
			quantity = st.number_input("Quantity", min_value=0.0, step=1.0, format="%.4f")
		with col3:
			st.markdown("**Price ($)**")
			st.write(f"{STOCK_PRICES.get(symbol, 0):,.2f}")
		with col4:
			st.markdown("&nbsp;", unsafe_allow_html=True)
			if st.button("Add", use_container_width=True, type="primary"):
				if quantity and quantity > 0:
					_add_row(symbol, float(quantity))
					st.success(f"Added {quantity} x {symbol}")
				else:
					st.error("Please enter a positive quantity.")

	st.divider()

	df = _build_dataframe()
	left, right = st.columns([3, 1])
	with left:
		st.subheader("Holdings")
		st.dataframe(df, use_container_width=True, height=360)
	with right:
		st.subheader("Summary")
		total = _compute_total(df)
		st.metric(label="Total Investment ($)", value=f"{total:,.2f}")
		if st.button("Clear All", type="secondary"):
			st.session_state.rows = []
			st.info("Cleared all entries.")

	st.divider()

	# Downloads
	col_a, col_b = st.columns(2)
	with col_a:
		csv_data = df.to_csv(index=False).encode("utf-8")
		st.download_button(
			label="Download CSV",
			data=csv_data,
			file_name=f"portfolio_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
			mime="text/csv",
			disabled=df.empty,
		)
	with col_b:
		txt_data = _build_txt(df, total)
		st.download_button(
			label="Download TXT",
			data=txt_data,
			file_name=f"portfolio_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
			mime="text/plain",
			disabled=df.empty,
		)


if __name__ == "__main__":
	main()


