import streamlit as st
import pandas as pd
import altair as alt

# ページ設定
st.set_page_config(page_title="民泊事業 融資計画計算", layout="wide")

# CSS: シンプルかつプロフェッショナルなデザイン
st.markdown("""
    <style>
    h1 { color: #1e3b6c; font-size: 28px; border-bottom: 2px solid #1e3b6c; padding-bottom: 10px; }
    h2 { color: #1e3b6c; font-size: 20px; margin-top: 20px; }
    </style>
""", unsafe_allow_html=True)

st.title("民泊事業 融資計画シミュレーション")

# --- 入力欄 ---
with st.sidebar:
    st.header("前提条件入力")
    loan_amount = st.number_input("借入希望額 (円)", value=25000000, step=100000)
    annual_rate = st.number_input("年利 (%)", value=1.8, step=0.1)
    years = st.number_input("返済期間 (年)", value=15)
    st.markdown("---")
    adr = st.number_input("想定客単価 (円)", value=25000)
    occupancy = st.slider("想定稼働率 (%)", 0, 100, 70)
    cleaning_fee = st.number_input("月間清掃費 (円)", value=80000)
    operating_cost = st.number_input("その他月間経費 (円)", value=266000)

# --- 計算 ---
r = annual_rate / 100
annual_repayment = loan_amount * (r * (1 + r)**years) / ((1 + r)**years - 1)
monthly_revenue = (adr * 30 * (occupancy / 100)) + cleaning_fee
monthly_expense = cleaning_fee + operating_cost
monthly_profit = monthly_revenue - monthly_expense
annual_cf = monthly_profit * 12

# --- 指標表示 ---
c1, c2, c3 = st.columns(3)
c1.metric("年間返済額", f"{int(annual_repayment):,} 円")
c2.metric("年間キャッシュフロー", f"{int(annual_cf):,} 円")
c3.metric("返済カバー率 (DSCR)", f"{annual_cf / annual_repayment:.2f}")

st.markdown("---")

# --- 可視化グラフ ---
st.subheader("収支構造の可視化")

chart_data = pd.DataFrame({
    '項目': ['年間売上', '年間経費', '年間返済額', '年間税引前利益'],
    '金額': [monthly_revenue * 12, monthly_expense * 12, annual_repayment, annual_cf - annual_repayment]
})

chart = alt.Chart(chart_data).mark_bar().encode(
    x=alt.X('項目', sort=None, axis=alt.Axis(labelAngle=0)),
    y='金額',
    color=alt.condition(
        alt.datum.金額 > 0,
        alt.value('#1e3b6c'),  # 青色（収益・利益）
        alt.value('#c0392b')   # 赤色（損失）
    )
).properties(height=400)

st.altair_chart(chart, use_container_width=True)

# --- 詳細テーブル ---
st.subheader("詳細収支表")
df = pd.DataFrame({
    "項目": ["月間売上", "月間経費", "月間営業利益", "年間営業利益"],
    "金額 (円)": [monthly_revenue, monthly_expense, monthly_profit, annual_cf]
})
st.table(df)