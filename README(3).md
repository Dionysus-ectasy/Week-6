# S&P 500 Stock Market Performance and Business Intelligence Dashboard

**AnalystLab Africa, Experience Lab Internship Programme, Week 6**
**Track A: Data Analytics**
**Author:** Divine Okezie Nwaoha

## 1. Project overview

A simulated financial research organisation needs to understand how individual S&P 500 stocks behaved between 2014 and 2017. The supplied file holds 497,472 daily records across 505 stock symbols. It cannot be read by eye, and raw prices are misleading: a $200 stock is not a better performer than a $50 stock, a one-day jump may be a stock split rather than a gain, and some stocks have incomplete histories.

This project turns the raw file into a trustworthy, interactive view of historical performance, returns, volatility and trading volume. It explores the data to answer:

1. How did stock prices change between 2014 and 2017, measured in percentage returns?
2. Which stocks recorded the highest and lowest returns?
3. How do returns and volatility differ across selected stocks?
4. How does trading volume vary across selected stocks?
5. Are there observable relationships between trading volume and daily price moves?
6. How did market performance vary across months and years?
7. Which records in the data cannot be trusted without verification?

The notebook lists the business questions in full, each with its calculation method and business interpretation.

**Intended users:** equity research analysts, portfolio and risk analysts, trading and operations analysts, and data team leads.

The analysis is done in a Jupyter Notebook and the dashboard is built with Plotly Dash. Both use Pandas, NumPy, Matplotlib, Seaborn and Plotly.

## 2. Project links

| Resource | Link |
|---|---|
| GitHub repository | https://github.com/Dionysus-ectasy/Week-6 |
| Google Drive project folder | [https://drive.google.com/drive/folders/1ORdZdGDXWrkUO8j-Nqc_Z_Sg-qWshMMJ?usp=sharing] |
| Recorded presentation (5 to 10 minutes) | [add recording link here] |
| LinkedIn post | [https://lnkd.in/p/dAZSijvu] |
| X post | [https://x.com/Deimoss003/status/2127338769535868936?a=5HpvqHnlb7_rj0fiATE&s=20] |

## 3. Folder contents

```
Week 6 – Divine Okezie Nwaoha – Data Analytics/
|-- week6_sp500_analysis.ipynb              Main notebook (inspection, cleaning, analysis, comparison, validation)
|-- scripts/                                Python data preparation scripts
|-- dashboard/                              Four-page Plotly Dash application (app.py)
|-- S&P 500 Stock Prices 2014-2017.csv      Raw dataset (input, never modified)
|-- sp500_clean.csv                         Cleaned dataset, 497,468 rows (created by the notebook)
|-- removed_placeholder_rows.csv            The 4 zero-volume rows removed (created by the notebook)
|-- charts/                                 Analytical visualisations (PNG)
|-- screenshots/                            Screenshots of all four dashboard pages
|-- 01_Project_Brief_and_Success_Criteria.pdf
|-- 02_Data_Quality_Assessment.pdf
|-- 03_KPI_Definition_Sheet.pdf
|-- 04_Validation_Report.pdf
|-- 05_Executive_Summary.pdf
|-- README.md                               This file
```

Rename the notebook, scripts and other items in the table above if your file names differ.

## 4. Requirements

- Python 3.10 or newer
- Libraries: `pandas`, `numpy`, `matplotlib`, `seaborn`, `plotly`, `dash`, `nbformat`, `jupyter` (or `ipykernel` if you use VS Code)

Install them with:

```
pip install pandas numpy matplotlib seaborn plotly dash nbformat jupyter
```

No other tools are required.

**Tools and attribution.** Python 3, pandas, NumPy, Matplotlib, Seaborn, Plotly, Dash, Jupyter Notebook and Visual Studio Code. Claude (Anthropic) was used as an AI assistant for drafting and reviewing code and documents. The analysis choices, the checks and the interpretation of results were reviewed by the author. The dataset, `S&P 500 Stock Prices 2014-2017.csv`, was supplied by AnalystLab Africa and the original file was kept unchanged.

## 5. How to reproduce the analysis

1. Put `S&P 500 Stock Prices 2014-2017.csv` and the notebook in the same folder.
2. Open the notebook in Jupyter or VS Code.
3. Choose **Restart Kernel**, then **Run All**, so the cells run from top to bottom.
4. The notebook will:
   - load and inspect the raw data,
   - convert `date` to a date type and add the year, month, quarter, daily change, daily return, daily range and moving average columns,
   - flag price anomalies and extreme moves,
   - save the cleaned dataset and the removed rows,
   - produce all tables and charts and run the validation checks.
5. To open the dashboard, run `python dashboard/app.py` and visit `http://127.0.0.1:8050` in a web browser.

Run the notebook before the dashboard, because the dashboard reads the cleaned dataset the notebook creates. The data preparation steps are all in the first sections of the notebook, so the cleaned dataset can be recreated from the raw file at any time. Re-run the validation cells after any change to the cleaning rules or the dashboard code.

## 6. Data preparation summary

| Check | Result |
|---|---|
| Rows and columns | 497,472 rows, 7 columns |
| Symbols and dates | 505 symbols, 1,007 trading dates |
| Coverage | 2 January 2014 to 29 December 2017 |
| Missing values | open 11, high 8, low 8, close 0. Never filled with zero. 7 open, 4 high and 4 low remain blank after cleaning |
| Duplicate symbol-date pairs | None |
| Zero-volume rows | 4 (DHR, O, UA, FTV). All also lack open, high and low. Removed as placeholders and saved separately |
| Row order | File was ordered by date. Re-sorted by symbol and date before any calculation |
| Price consistency | 9 rows have a close outside the day's high-low range. Kept and flagged as `price_anomaly` |
| Extreme daily moves | 39 moves beyond +/-25% across 30 stocks. Kept and flagged as `extreme_move`. Flagged stocks are kept out of rankings |
| Incomplete histories | 26 of 505 symbols lack some of the 1,007 dates. 479 have the full history |
| Cleaned dataset | 497,472 - 4 = 497,468 rows |
| Eligible stocks | 449 (full history and no flag). Only these are ranked or used for market-wide statistics |

All calculations are done separately for each stock, in date order. The full list of checks and decisions is in `02_Data_Quality_Assessment.pdf`, and every figure shown in the dashboard is defined once in `03_KPI_Definition_Sheet.pdf`.

## 7. Key interpretation notes

- **Historical only.** The data covers 2014 to 2017. Nothing here describes current markets or predicts future returns, and this project is not investment advice.
- **Price returns only.** There is no adjusted-close column and no corporate-action table, so splits, spin-offs and dividends cannot be verified. Returns exclude dividends.
- **Corporate actions.** A one-day move beyond 25% is treated as a possible corporate action until verified, for example LNT +101% on 2016-05-20 and NI -63% on 2015-07-02. The 25% threshold is a judgement, not a market standard.
- **Currency.** The file has no currency column, so prices are assumed to be US dollars. This was not verified from a source document.
- **Incomplete histories and membership.** Symbols were not necessarily S&P 500 members for the whole period, so findings are not presented as index-wide facts.
- **Eligible set.** Removing flagged and incomplete stocks may remove genuine large winners and losers.
- **Volume.** Volume is a share count, not a money value. It is not comparable across very different share prices, and it is lowest on shortened sessions, so low volume does not always mean low interest.
- **Volatility.** Annualised volatility is daily volatility x sqrt(252) and assumes independent daily returns.
- **Return per unit of risk.** This is average daily return divided by daily volatility. No risk-free rate is used, so it is not a Sharpe ratio.
- **Market index.** The equal-weighted index of eligible stocks is not the official S&P 500.
- **Correlation is not causation.** Volume and price moves are associated, but one does not cause the other.

## 8. Main findings

1. The market rose broadly but unevenly. Among the 449 eligible stocks the median return was +48.7% and 82% finished higher, ranging from RRC -79% to AVGO +388%.
2. The six compared stocks had very different outcomes: AMZN +193.9%, MSFT +130.2%, AAPL +114.2%, JPM +83.7%, JNJ +53.5% and XOM -16.2%.
3. Volatility alone did not predict returns. AMZN had the highest annualised volatility (29.6%) and the highest return, but XOM (17.9%) lost money while calmer JNJ (14.1%) gained 53.5%.
4. MSFT matched AMZN's return per unit of risk (0.067 each) with far less volatility.
5. Volume tracks the size of price moves, not their direction. Its correlation with the absolute daily return is +0.52 to +0.74, and with the signed return it is -0.07 to +0.03.
6. Volume depends on the calendar. The lowest-volume day of every compared stock was the day after Thanksgiving or Christmas Eve.
7. The data hides corporate actions. 39 daily moves beyond 25% across 30 stocks look like splits or spin-offs, and ranking without removing them would give wrong answers.
8. Market stress was short and sharp. The weakest months were August 2015 (-5.5%) and January 2016 (-5.2%), each followed by a strong rebound.

Recommendations and limitations are in `05_Executive_Summary.pdf`.

## 9. The dashboard

The dashboard has four pages with shared stock and date filters on every page.

| Page | Contents |
|---|---|
| Market Overview | Total symbols, trading records, date range, average closing price, median stock return, share of stocks that rose, equal-weighted market index |
| Stock Price Performance | Closing and indexed price, open, high and low comparison, daily price change and range, 20-day and 50-day moving averages |
| Returns and Volatility | Daily percentage returns, average daily return, return distribution, annualised and rolling volatility, return per unit of risk |
| Trading Volume Analysis | Volume trends, average volume, highest and lowest volume days, volume against size and direction of price moves |

If no stock is selected, a plain message appears instead of an error. Reversed dates and one-day ranges are also handled. Every page carries a footnote stating the main assumptions and limitations. Screenshots of all four pages are in the `screenshots` folder.

## 10. Validation

Each dashboard value was recalculated from the original CSV by separate code that does not use the cleaned file or the dashboard, then compared with what the dashboard produces for the same filter settings.

| Area checked | Result |
|---|---|
| Row reconciliation (497,472 - 4) | Matched |
| Symbols, dates and date range | Matched |
| Average closing price, three filter settings | Matched ($176.34, $187.47, $103.20) |
| Median return (+48.7%), share that rose (82%), eligible set (449) | Matched |
| Daily returns, 6,036 values | Max difference 0 |
| 20-day and 50-day moving averages, 12 series | Max difference 0 |
| Volatility, return, volume and correlation | Matched |
| Filter tests, including reversed dates | Returned exactly the expected rows |
| Edge cases (nothing selected, one-day range) | No errors |
| Data-quality flags (9 anomalies, 39 extreme moves) | Matched |

**19 of 19 checks passed, with no unexplained differences.** Returns and moving averages were also checked by hand on worked examples. The checks confirm that the dashboard computes what the KPI definitions say. They do not confirm that the CSV itself is accurate or adjusted for corporate actions. Full results are in `04_Validation_Report.pdf`.

## 11. Project schedule

The work was planned as six stages: inspect, clean, analyse, build, validate, and document and present. Each stage had an exit check that had to pass before the next began, for example the row reconciliation before analysis and the independent recalculation before documentation. This caught errors early and left the last days free for validation, documentation and the recording instead of rework. The schedule and the success criteria (SC1 to SC6, all met) are in `01_Project_Brief_and_Success_Criteria.pdf`.
