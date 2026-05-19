# CSV Fallback Data

Place CSV files here named `{TICKER}.csv` (uppercase) to serve as a fallback
when yfinance is unavailable.

## Expected CSV format

```
Date,Open,High,Low,Close,Volume,Adj Close
2023-01-03,130.28,130.90,124.17,125.07,112117500,124.63
2023-01-04,126.89,128.66,125.08,126.36,89113600,125.91
...
```

- **Date** column is required (YYYY-MM-DD format).
- **Close** column is required.
- All other columns (Open, High, Low, Volume, Adj Close) are optional.
- Column names are case-insensitive.
