# FPL-analytics

A lightweight foundation for an FPL analytics tool focused on:
- Stats aggregation similar to nextxi.app
- xPoints projection
- Transfer suggestions similar to fantasyfootballhub.co.uk

## What is included

- `fpl_analytics/data_sources.py`: API client scaffolding for:
  - FPL API endpoints used in the public Postman collection
  - Fotmob player stats endpoint
  - SofaScore player stats endpoint
- `fpl_analytics/predictor.py`:
  - `compute_xpoints(...)` for position-aware xPoints projection
  - `suggest_transfers(...)` for budget- and position-valid transfer suggestions
- `tests/test_predictor.py`: focused unit tests for projection and transfer logic

## Run tests

```bash
python -m unittest tests/test_predictor.py -v
```
