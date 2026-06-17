import streamlit as st
st.image("logo.jpg")
# Tiêu đề app
st.title("APP TÍNH THUẾ THU NHẬP CÁ NHÂN_ĐỀ TÀI 7_ĐOÀN ANH GIÀU")
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Smart Tax Advisor 2026", page_icon="💰", layout="wide")

PERSONAL_DEDUCTION = 15_500_000
DEPENDENT_DEDUCTION = 6_200_000

TAX_BRACKETS = [
    (10_000_000, 0.05),
    (30_000_000, 0.10),
    (60_000_000, 0.20),
    (100_000_000, 0.30),
    (float("inf"), 0.35),
]

def calculate_tax(income):
    tax = 0
    previous = 0
    for limit, rate in TAX_BRACKETS:
        if income > limit:
            tax += (limit - previous) * rate
            previous = limit
        else:
            tax += (income - previous) * rate
            break
    return max(0, tax)

def tax_health_score(salary, tax, dependents):
    score = 100
    ratio = tax / salary if salary else 0

    if ratio > 0.20:
        score -= 40
    elif ratio > 0.15:
        score -= 30
    elif ratio > 0.10:
        score -= 20
    elif ratio > 0.05:
        score -= 10

    score += min(dependents * 5, 20)
    return max(0, min(score, 100))

st.title("💰 Smart Tax Advisor 2026")
st.caption("Personal Income Tax Dashboard")

salary = st.number_input("Monthly Gross Salary (VND)", 0, 500_000_000, 30_000_000, 1_000_000)
dependents = st.number_input("Number of Dependents", 0, 20, 0)

insurance = salary * 0.105

taxable_income = max(
    0,
    salary
    - insurance
    - PERSONAL_DEDUCTION
    - dependents * DEPENDENT_DEDUCTION,
)

tax = calculate_tax(taxable_income)
net_salary = salary - insurance - tax

annual_tax = tax * 12
annual_net = net_salary * 12

score = tax_health_score(salary, tax, dependents)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Taxable Income", f"{taxable_income:,.0f}")
c2.metric("Monthly Tax", f"{tax:,.0f}")
c3.metric("Net Salary", f"{net_salary:,.0f}")
c4.metric("Tax Health Score", f"{score}/100")

tab1, tab2, tab3, tab4 = st.tabs(
    ["📊 Dashboard", "📈 Salary Simulator", "📅 Annual Forecast", "🤖 AI Assistant"]
)

with tab1:
    pie_df = pd.DataFrame({
        "Category": ["Tax", "Insurance", "Take Home"],
        "Amount": [tax, insurance, net_salary]
    })

    fig = px.pie(
        pie_df,
        names="Category",
        values="Amount",
        hole=0.5,
        title="Income Allocation"
    )
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    salaries = []
    taxes = []

    for s in range(10_000_000, 101_000_000, 5_000_000):
        taxable = max(0, s - s * 0.105 - PERSONAL_DEDUCTION)
        salaries.append(s)
        taxes.append(calculate_tax(taxable))

    sim_df = pd.DataFrame({
        "Salary": salaries,
        "Tax": taxes
    })

    fig = px.line(
        sim_df,
        x="Salary",
        y="Tax",
        markers=True,
        title="Salary vs Tax"
    )

    st.plotly_chart(fig, use_container_width=True)

with tab3:
    st.metric("Estimated Annual Tax", f"{annual_tax:,.0f} VND")
  st.metric("Estimated Annual Net Income", f"{annual_net:,.0f} VND")

    months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]

    forecast_df = pd.DataFrame({
        "Month": months,
        "Tax": [tax] * 12
    })

    fig = px.bar(
        forecast_df,
        x="Month",
        y="Tax",
        title="Annual Tax Forecast"
    )

    st.plotly_chart(fig, use_container_width=True)

with tab4:
    st.subheader("🤖 Tax Assistant")

    question = st.text_input("Ask a question about your tax situation")

    if question:
        q = question.lower()

        if "tax" in q:
            st.success(
                f"Monthly tax: {tax:,.0f} VND\n\nAnnual tax: {annual_tax:,.0f} VND"
            )

        elif "salary" in q or "income" in q:
            st.info(
                f"Gross salary: {salary:,.0f} VND\n\nNet salary: {net_salary:,.0f} VND"
            )

        elif "dependent" in q:
            deduction = dependents * DEPENDENT_DEDUCTION
            st.info(
                f"Dependents: {dependents}\n\nMonthly deduction: {deduction:,.0f} VND"
            )

        else:
            st.warning(
                "Try asking: How much tax do I pay? | What is my net salary? | How many dependents do I have?"
            )

st.divider()
st.caption("Educational project. Verify tax rules against official regulations before real-world use.")
