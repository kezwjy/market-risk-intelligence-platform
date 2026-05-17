"""
Portfolio Service

Responsible for all business logic related to portfolio management:
- creating and persisting portfolios
- adding and removing assets
- validating and rebalancing weights
- retrieving portfolio data for downstream analytics

This service acts as the intermediary between the portfolio router and the
database / analytics layers. It does not perform financial calculations
directly — those are delegated to the analytics package.

Full implementation is delivered in Task 3.1 (Portfolio Input System) and
Task 8.1 (Portfolio API).
"""
