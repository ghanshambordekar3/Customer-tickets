# Business Answers

Candidate name: Ghansham Bordekar
Date: 2026-07-28

---

## Q1. Which category or region has the worst SLA breach rate, and what's actually driving it?

**Answer:**
- **Worst Category-Region Combination:** **Damaged Goods in the West region** has the worst SLA breach rate at **71.6%** (96 out of 134 tickets breached SLA).
- **Worst Category Overall:** **Account Access** has the highest SLA breach rate at **67.1%**, closely followed by **Delivery Delay** at **66.3%** and **Damaged Goods** at **64.1%**.
- **Worst Region Overall:** **West** has the worst SLA breach rate at **66.6%**, followed by **South** at **66.4%**.

**What is actually driving it?**
1. **Resolution Time Breaches (Not Response Time):** Analysis shows that **0.0%** of SLA breaches are caused by first response times. In fact, all response times in the dataset are strictly within the designated limits (Critical <= 2h, High <= 8h, Medium <= 24h, Low <= 48h). Therefore, **100% of the SLA breaches are driven by resolution times exceeding their limits**.
2. **Systemic Delay in West / Damaged Goods:** For the Damaged Goods category in the West region, the median resolution time is **121.1 hours** for Low-priority tickets (compared to the global median of 96.0 hours) and **51.7 hours** for Medium-priority tickets (compared to the global median of 48.8 hours). This systemic slow-down in resolving physical goods issues (which might involve logistics/warehouse verification in the West) is the primary driver.

**How you checked it (query/method):**
We cleaned the negative resolution times (taking absolute values) and imputed the missing resolution times where resolved dates were present. We then mapped the priority thresholds (Critical: 4h, High: 12h, Medium: 36h, Low: 72h) and compared them with response and resolution times:
```python
df['resp_limit'] = df['priority'].map({'Critical': 2, 'High': 8, 'Medium': 24, 'Low': 48})
df['res_limit'] = df['priority'].map({'Critical': 4, 'High': 12, 'Medium': 36, 'Low': 72})
df['resp_breached'] = df['first_response_time_hours'] > df['resp_limit']
df['res_breached'] = df['resolution_time_hours_clean'] > df['res_limit']
```

---

## Q2. Is there a relationship between priority and resolution time? Which agent(s) deviate, and by how much?

**Answer:**
- **General Relationship:** Yes, there is a strong inverse relationship as expected. Higher priority tickets have significantly shorter resolution times:
  - **Critical:** Mean = 8.05 hours, Median = 5.6 hours (SLA = 4h)
  - **High:** Mean = 27.06 hours, Median = 18.2 hours (SLA = 12h)
  - **Medium:** Mean = 76.42 hours, Median = 48.8 hours (SLA = 36h)
  - **Low:** Mean = 134.22 hours, Median = 96.0 hours (SLA = 72h)

- **Agent Deviations:**
  - **AGENT_07** heavily deviates from this pattern and is exceptionally slow across **all** priorities:
    - **Low Priority:** Mean resolution of **890.0 hours** vs. global mean of 134.2 hours (deviation of **+755.7 hours**).
    - **Medium Priority:** Mean resolution of **457.7 hours** vs. global mean of 76.4 hours (deviation of **+381.3 hours**).
    - **High Priority:** Mean resolution of **158.4 hours** vs. global mean of 27.1 hours (deviation of **+131.4 hours**).
    - **Critical Priority:** Mean resolution of **45.5 hours** vs. global mean of 8.1 hours (deviation of **+37.4 hours**).
  - On the positive side, **AGENT_04**, **AGENT_05**, and **AGENT_02** are the fastest, resolving Low priority tickets in ~86-88 hours (deviating by **-45 to -48 hours** faster than average).

**How you checked it (query/method):**
We calculated the global mean resolution time for each priority and compared it against the mean resolution time of each agent grouped by priority:
```python
agent_perf = df.groupby(['agent_id', 'priority'])['resolution_time_hours_clean'].agg(['count', 'mean']).reset_index()
global_means = df.groupby('priority')['resolution_time_hours_clean'].mean().to_dict()
agent_perf['global_mean'] = agent_perf['priority'].map(global_means)
agent_perf['deviation_hours'] = agent_perf['mean'] - agent_perf['global_mean']
```

---

## Q3. Which customer(s) show frequent reopened tickets or low CSAT scores? Agent-driven, category-driven, or something else?

**Answer:**
- **Frequent Reopens:** **CUST_133** and **CUST_084** have the most reopened tickets (**9 reopens** each), followed by **CUST_097**, **CUST_040**, **CUST_057**, and others with **7 reopens** each.
- **Low CSAT Scores:** **CUST_089** (mean CSAT **3.36** over 22 rated tickets) and **CUST_037** (mean CSAT **3.50** over 28 rated tickets) have the lowest scores.

- **Is it Agent or Category-Driven?**
  1. **Not Customer-Specific Agent Lock-in:** The top reopened customers had their tickets handled by a wide array of different agents (e.g. CUST_133's tickets were distributed across all 15 agents). This means it is not a single bad agent causing issues for these specific customers.
  2. **Agent-Driven Overall:** Looking at the entire dataset, **AGENT_14** has the lowest mean CSAT (**3.86**) and the highest reopen rate (**12.8%**), followed closely by **AGENT_15** (CSAT **3.89**, reopen rate **11.4%**). 
  3. **Category-Driven Overall:** Reopen rates are relatively stable across categories (~9.6% to ~10.9%), but CSAT is noticeably lower for **Account Access** (mean **3.93**) and **Other** (mean **3.95**) compared to **Damaged Goods** (mean **4.03**).

**How you checked it (query/method):**
We computed the reopened ticket counts and mean CSAT scores per customer. We then analyzed the agent and category distributions for the top affected customers and verified the correlation using:
```python
# Reopen rates and CSAT by agent and category
df.groupby('agent_id')['status'].apply(lambda x: (x == 'Reopened').mean() * 100)
df.groupby('category')['csat_score'].mean()
```

---

## Q4. What data quality issues did you find, and how did you handle them?

**Answer:**
We discovered several significant data quality issues in `customer_tickets.csv`:

1. **Negative Resolution Times (88 rows):**
   - *Issue:* 88 tickets had negative values for `resolution_time_hours` (e.g., `-18.2`).
   - *Handling:* These values were likely sign-errors during data entry since their absolute values align with the dates. We took the absolute value (`abs(x)`) of all resolution times.
2. **Missing Resolution Times with Resolved Dates (677 rows):**
   - *Issue:* 677 tickets had a valid `resolved_date` but `resolution_time_hours` was `NaN`.
   - *Handling:* We imputed these by calculating the difference in days: `(resolved_date - created_date) * 24`. If the ticket was resolved on the same day, we imputed using the median resolution time for that ticket's priority.
3. **Inconsistent Date Formats & Low Precision:**
   - *Issue:* `created_date` and `resolved_date` are only daily precision (YYYY-MM-DD), causing direct date-subtraction to differ from the precise decimal hours in `resolution_time_hours` (3,235 rows differed by > 0.1 hours).
   - *Handling:* We treated the `resolution_time_hours` column as the ground truth for precise measurements, using date calculations only for imputations.
4. **Status vs. Date Inconsistencies:**
   - *Issue:* 94 Closed and 381 Resolved tickets were missing `resolved_date`. 
   - *Handling:* These remained as missing dates, but their resolution times were excluded from SLA breach calculations if they could not be imputed, or treated as breached if they already exceeded standard thresholds.
5. **Missing created_date (73 rows):**
   - *Issue:* 73 tickets lacked a `created_date`.
   - *Handling:* Kept as is since core metrics (response/resolution hours) were still populated.

---

## Q5. If you could track exactly one metric weekly to catch support problems early, what would it be and why?

**Answer:**
We recommend tracking the **Resolution SLA Breach Rate** (percentage of resolved/closed tickets that exceeded their priority-based resolution hours SLA).

**Why?**
1. **Response Time is Already Optimal:** As proven by the data, the support team meets response SLAs 100% of the time. Tracking response metrics provides no signal of breakdown.
2. **Direct Link to Customer Frustration:** Resolution time is the single largest driver of SLA breaches and directly correlates with low CSAT scores and higher reopened rates.
3. **Early Warning System:** A weekly spike in the Resolution SLA Breach Rate immediately flags operational bottlenecks (e.g., agent overload, supply chain delay for damaged goods, or system access failures) before they lead to a drop in customer satisfaction.

---

## Anything else you'd flag if this were a real dataset at FreightFox?

1. **Investigate AGENT_07:** This agent's resolution times are 3-6x higher than the team average across all priorities. They might need additional training, or they might be cherry-picking/getting assigned highly complex tickets.
2. **Audit System Integrity on Reopened Tickets:** Many reopened tickets have missing resolved dates or incorrect resolution hours, indicating that the ticketing system is not capturing state transitions correctly when a ticket is reopened and re-resolved.
3. **Region-Specific SLA Slack:** The West and South regions show higher breach rates. If FreightFox relies on regional partners or local hubs, these hubs should be audited for operational delay.
