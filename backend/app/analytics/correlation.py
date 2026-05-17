"""
Correlation Analytics

Provides functions for computing asset correlation matrices:
- pairwise Pearson correlation of daily returns across portfolio assets
- heatmap-ready output (list of lists or dict-of-dicts) for frontend rendering
- rolling correlation support for dynamic analysis

Inputs are a pandas DataFrame where each column is an asset's daily return
series. Missing values are handled via pairwise complete observations.

Full implementation is delivered in Task 4.6 (Correlation Matrix).
"""
