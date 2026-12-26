# 🦉 Zippto Night Owl

**Are late-night grocery orders making money or losing it?**

[**Live dashboard**](https://zippto-night-shift.streamlit.app) · [**Report**](https://docs.google.com/document/d/13u8tBqidxdWzo9qw_W8D0QDN11ZUsYCl3op0LcA1AWo/edit?usp=sharing) · [PDF](report/zippto_report.pdf)

The dashboard sleeps when idle. If you see a wake-up screen, give it a minute or two.

## The verdict

> **Stop free night delivery. Keep nights on trial in Bengaluru and Mumbai. Pause or merge night stores in Hyderabad and Gurugram.**

Zippto opened midnight to 4 AM delivery in four cities and gave a random half of users free delivery. The CFO thinks nights burn cash. Growth thinks they build a habit.

## What the data says

| Since launch | Night | Day |
|---|---|---|
| Profit per order | **-₹21.52** | ₹97.17 |
| Average order value | ₹475 | ₹575 |
| Delivered on time | 80.3% | 66.6% |
| Refund rate | 2.72% | 1.81% |

| City | Profit per night order |
|---|---|
| Hyderabad | -₹52.14 |
| Gurugram | -₹50.65 |
| Mumbai | -₹9.41 |
| Bengaluru | -₹1.77 |

- **Break-even:** a night store needs about 47 orders a night and gets about 33.
- **Free delivery:** night orders rose 14.85%, but the lift faded from 36.6% in week 1 to about 0% in week 8.
- **Cost of the offer:** night profit per user fell from ₹40.30 to ₹27.82, before store cost.

## How it was built

```mermaid
flowchart LR
    A[Raw data<br>340,249 rows] --> B[clean.py<br>316,981 delivered orders]
    B --> C[SQL<br>12 questions]
    B --> D[experiment.py<br>A/B test]
    B --> E[Streamlit<br>dashboard]
```

**Cleaning:** converted UTC times to IST, merged city spellings, removed 3,702 duplicate rows and test orders, and joined refunds to their orders.

**Profit per order:** 22% of (order value - discount) + delivery fee - rider - ₹7 packaging - night store cost. Refunds are not deducted.

## Limits

- Eight weeks is too short to judge long-term habit.
- The test compares free and paid delivery, not night service against none.
- Deducting refunds would lower profit further.

## Run it yourself

The dataset is not included. Unzip it into `data/`, then:

```
pip install pandas duckdb scipy streamlit plotly pyarrow
python clean.py
python run.py sql\q02.sql
python experiment.py
python app/prepare.py
python -m streamlit run app/app.py
```

Built with Python, DuckDB SQL, pandas, SciPy, Streamlit and Plotly, with help from an AI assistant (Claude).
