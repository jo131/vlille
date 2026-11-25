# V'Lille availability pipeline

Data pipeline collecting real-time bike availability for the V'Lille
bike-sharing system (Lille, France), with a forecasting model built on top.

## Goal
Predict the number of available bikes per station 1 hour ahead.

## Architecture
API (GBFS) -> raw storage (bronze) -> cleaned table (silver) -> features -> model

## Data source
GBFS feed published by ilévia, via transport.data.gouv.fr (no API key required).

## Run
    pip install -r requirements.txt
    python collect.py

## Status
- [x] Data collection (every 5 minutes, DuckDB)
- [ ] Weather data (Open-Meteo)
- [ ] Data quality tests
- [ ] Feature table and model
- [ ] Docker and orchestration
- [ ] Dashboard

## Known data gaps
(to be documented)