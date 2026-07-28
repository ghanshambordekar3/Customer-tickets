# Customer Support Analytics — FreightFox Assignment

This project provides an end-to-end customer support analysis and interactive dashboard built on top of a 5,000-row ticket-level dataset (`customer_tickets.csv`).

## 📁 Repository Structure
- `customer_tickets.csv` — The raw dataset containing ticket-level events.
- `customer_tickets_clean.csv` — Cleaned and pre-processed dataset.
- `BUSINESS_ANSWERS.md` — Detailed written answers and methodologies for the 5 business questions.
- `app.py` — The Streamlit application containing the interactive metrics dashboard.
- `BUSINESS_ANSWERS_template.md` — Template file for the business answers.
- `explore.py` & `detailed_analysis.py` — Scripts containing data inspection and diagnostic cleaning steps *(used during development; not included in this repository)*.

---

## 🚀 Setup & Execution Instructions

### Prerequisites
Make sure you have **Python 3.8+** installed.

### 1. Install Dependencies
Run the following command to install the required libraries:
```bash
pip install streamlit plotly pandas
```

### 2. Prepare the Clean Data
Before running the dashboard, execute the analysis script to perform the data cleaning and output `customer_tickets_clean.csv`:
```bash
python detailed_analysis.py
```
*(Note: A pre-cleaned dataset has already been generated in the root of the workspace for convenience.)*

### 3. Run the Dashboard
To start the interactive Streamlit dashboard locally, run:
```bash
streamlit run app.py
```
The application will automatically open in your default browser at `http://localhost:8501`.

---

## 📈 Summary of Key Insights

1. **SLA Breaches:** 
   - **Response SLA is met 100% of the time**. 
   - **SLA breaches are 100% driven by resolution delays**.
   - The worst-performing category/region combination is **Damaged Goods in the West region** with a **71.6% SLA breach rate**, caused by elevated resolution times.
2. **Priority vs. Resolution:**
   - Higher priority tickets are resolved much faster (Critical ~8 hours mean vs Low ~134 hours mean).
   - **AGENT_07** heavily deviates from this, taking an average of **890 hours** on Low priority tickets (+755.7 hours above the global average) and is slow across all priority tiers.
3. **At-Risk Customers & Agents:**
   - **CUST_133** and **CUST_084** show the highest reopened ticket counts.
   - **AGENT_14** exhibits the highest individual reopen rate (12.8%) and the lowest average CSAT score (3.86).
4. **Data Quality Fixes:**
   - Corrected **88 negative resolution times** (converted to absolute value).
   - Imputed **677 missing resolution times** using date differences (`resolved_date - created_date`).
