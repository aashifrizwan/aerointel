# AeroIntel System Architecture

## Overview

AeroIntel is a modular commercial analytics application using
a Streamlit presentation layer and independently testable
Python analytical modules.

## Application Components

    Browser
       |
    Streamlit Community Cloud
       |
    app.py - Navigation and routing
       |
       +-- Commercial Overview
       +-- Customer Intelligence
       +-- Distribution Economics
       +-- Network Economics
       |
    Python analytical engines
       |
    Synthetic operational and booking datasets

## Repository Structure

    aerointel/
    |-- app.py
    |-- pages/
    |   |-- 00_Commercial_Overview.py
    |   |-- 01_Customer_Intelligence.py
    |   |-- 02_Distribution_Economics.py
    |   `-- 03_Network_Economics.py
    |-- src/
    |   |-- data_loader.py
    |   |-- commercial_metrics.py
    |   |-- customer_intelligence.py
    |   |-- distribution_economics.py
    |   `-- route_economics.py
    |-- data/raw/
    |-- tests/
    |-- docs/
    |-- requirements.txt
    `-- requirements.lock.txt

## Design Decisions

### Modular analytical engines

Commercial calculations are implemented independently of
Streamlit, allowing unit testing and potential future API reuse.

### CSV-based MVP

Static synthetic datasets were selected to minimise infrastructure
complexity during initial development. The application does not
currently require a database or external API.

### Separate operational data

Booking records and simulated flight operations are maintained
as independent datasets. Operational revenue is not represented
as a reconciliation of the booking dataset.

### Explainable commercial models

Customer segmentation and scenario simulations use explicit
business rules and configurable assumptions rather than
unvalidated machine learning models.

## Deployment

Source code is hosted on GitHub.

Streamlit Community Cloud builds the application using the
Python dependencies defined in requirements.txt.

Updates pushed to the deployed branch trigger application
redeployment.

## Testing Strategy

- Dataset schema and business rule validation.
- Commercial KPI reconciliation.
- Historical customer analysis date boundaries.
- Distribution scenario validation.
- Capacity and operating cost validation.
- Streamlit application integration tests.

## Security and Privacy

The application uses synthetic customer identifiers and contains
no real customer records or airline financial information.

The MVP does not implement production authentication,
role-based access controls or enterprise data governance.

## Future Architecture

A future release may introduce SQLite or PostgreSQL,
scheduled data ingestion, analytical APIs and read-only
integration with AeroCloud.
