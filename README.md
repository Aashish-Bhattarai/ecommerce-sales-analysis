# Does this retailer keep the customers it acquires?

**The question.** This business spends to acquire customers. Each one either
buys once and disappears, or comes back and buys repeatedly. Which describes
this retailer — and what is the difference worth?

The answer decides where the marginal marketing pound goes: into acquiring more
first-time buyers, or into bringing existing ones back.

## Data

**UCI Online Retail II** — every transaction of a UK-registered, non-store
online giftware retailer from **2009-12-01 to 2011-12-09**, **1,067,371 invoice
lines** across two Excel sheets. Many customers are wholesalers, which matters
for interpretation.

- Source: [UCI ML Repository, dataset 502](https://archive.ics.uci.edu/dataset/502/online+retail+ii).
  Chen, D. (2019). *Online Retail II.* DOI 10.24432/C5CG6D. Licence: CC BY 4.0.
- Downloaded, parsed and cached by
  [`src/download_data.py`](src/download_data.py): `python -m src.download_data`.
  The 45 MB source file is not committed.

This replaces an earlier version of this project that used data I generated
myself, where every "insight" was an artifact of the generator.

## Method

Clean the transaction log, build monthly acquisition cohorts, measure what
fraction of each cohort returns in later months, then quantify the revenue split
between one-time and repeat buyers and segment the base with RFM.

### The cleaning is the hard part, and it contains a trap

The two Excel sheets are **not disjoint**. "Year 2009-2010" runs to 2010-12-09
while "Year 2010-2011" begins 2010-12-01, so nine days appear **twice** — 1,088
invoices, 45,046 rows, with identical timestamps in both copies.

`drop_duplicates()` does not remove them, because the sheet-name column differs
between the copies. Comparing only transaction fields finds **34,335** duplicate
rows against **12,133** by the naive check — **22,202 rows a standard clean
would silently double-count**, inflating revenue by ~£308,000.

| Step | Rows | % of raw |
|---|---|---|
| Raw | 1,067,371 | 100.0 |
| De-duplicate (ignoring sheet name) | 1,033,036 | 96.8 |
| Drop cancellations (`C` invoices) | 1,013,932 | 95.0 |
| Keep 5-digit product codes only | 1,009,142 | 94.5 |
| Drop non-positive quantity/price | 1,003,214 | 94.0 |
| Drop rows with no Customer ID | **776,577** | **72.8** |

**Analysis set: 776,577 lines, 5,852 customers, 36,594 orders, £17,068,568.**

Excluded and quantified rather than quietly dropped: 243,007 rows (22.8%) have
no Customer ID and carry 13.7% of gross line value; 19,494 cancellation lines
worth −£1,526,668; 62 distinct non-product stock codes (`POST`, `DOT`, `M`,
`BANK CHARGES`, `AMAZONFEE`…).

**Right-censoring is handled explicitly.** Data ends 2011-12-09, so a customer
acquired in November 2011 cannot show 12-month retention. Cohort/period cells
outside the observation window are left blank, not counted as zero, and the
one-time/repeat split uses only customers with ≥6 months of follow-up.

## Findings

### 1. The business runs on repeat buyers, overwhelmingly

Among 5,016 customers with at least six months of observation:

| | One-time buyers | Repeat buyers |
|---|---|---|
| Customers | 1,168 (23.3%) | 3,848 (76.7%) |
| Revenue | £384,357 (**2.3%**) | £16,045,278 (**97.7%**) |
| Mean lifetime revenue | £329 | **£4,170** |

**A repeat buyer is worth 12.7× a one-time buyer.** Repeat customers are 77% of
the base but 98% of revenue.

*Implication:* moving a customer from their first order to their second is worth
far more than acquiring another first-timer. For a wholesale-heavy business this
is intuitive — but it is now measured, and the 12.7× ratio is the number to put
against any acquisition-versus-retention budget argument.

### 2. Retention collapses immediately, then holds

Averaged across cohorts, using only observable cells:

| Months since first order | 1 | 3 | 6 | 9 | 12 |
|---|---|---|---|---|---|
| % of cohort ordering | 21.0% | 21.7% | 17.9% | 15.3% | 18.3% |

The entire loss happens in the first month — from 100% to 21% — after which the
curve is **flat**, drifting only from ~21% to ~18% over the following year.

*Implication:* there are effectively two populations, one that never returns and
one that keeps buying, and which one a customer belongs to is decided almost
immediately. Reactivation effort belongs in the weeks after a first order, not
in quarterly campaigns. Consistent with this, the probability of ordering again
*rises* with every order placed: 76.7% after the first, 80.2% after the second,
85.8% after the seventh.

### 3. There is a named, sized list to act on

RFM segmentation of all 5,852 customers (quintile scores on recency, frequency,
monetary value):

| Segment | Customers | % customers | % revenue | Mean orders | Mean days since last order |
|---|---|---|---|---|---|
| Champions | 1,476 | 25.2% | **69.2%** | 15.6 | 20 |
| Loyal | 1,207 | 20.6% | 14.2% | 5.4 | 78 |
| At risk (was valuable) | 358 | 6.1% | 6.1% | 7.6 | 343 |
| Needs attention | 852 | 14.6% | 4.5% | 2.2 | 261 |
| Lost | 1,508 | 25.8% | 3.6% | 1.2 | 457 |
| New / promising | 451 | 7.7% | 2.4% | 1.5 | 28 |

**358 previously-frequent customers have gone quiet** — averaging 7.6 orders
each and £2,889 lifetime revenue, but 343 days since their last order. Together
they represent **£1,034,101, or 6.1% of all revenue**.

*Implication:* unlike the first two findings, this converts directly into a
task. It is a specific list of 358 accounts, each with a real purchase history,
that can be handed to account management this week.

Note also the concentration risk: **Champions are a quarter of customers and
69.2% of revenue.** That is a dependency worth monitoring, not just celebrating.

## What this data cannot tell you

1. **22.8% of transaction lines have no customer ID** and are excluded from every
   customer-level figure. If those differ systematically, the retention picture
   is biased in an unknown direction.
2. **No cost, margin or marketing data.** Everything here is revenue, not profit,
   and there is no acquisition cost — so "spend more on retention" cannot be
   turned into an ROI.
3. **No causality.** Observational data cannot distinguish customers who returned
   *because* of something the business did from those who always would have. Any
   reactivation programme should run with a holdout.
4. **No reason for churn** — no complaint, delivery, stock-out or competitor data.
5. **Wholesale mixed with retail**, with no flag separating them. Consumer-retail
   loyalty intuitions may not transfer.
6. **Two years, one UK retailer, ending 2011.** Giftware demand is strongly
   seasonal and the window spans two Christmases; separating seasonality from
   trend needs a longer series. Nothing generalises to other retailers.
7. **Right-censoring is handled, not eliminated.** Recent cohorts remain thinly
   observed; the month-11 and month-12 upticks average over only 14 and 13
   cohorts respectively and should not be read as genuine recovery.

## Reproducing

```bash
python -m venv .venv && .venv/Scripts/activate   # Windows
pip install -r requirements.txt
python -m src.download_data     # ~45 MB download, then a few minutes to parse
jupyter notebook notebooks/sales_analysis.ipynb
```

The committed notebook has all output cells intact. Executed on Python 3.13
with pandas 3.0.5 and NumPy 2.5.2.
