# AeroIntel

AeroIntel is an independent airline commercial intelligence
and decision-support application built with Python and Streamlit.

It explores how airline commercial teams can analyse booking
performance, understand customer behaviour, evaluate distribution
costs and model route operating economics.

All datasets and financial assumptions are synthetic.

## Live Application

https://aerointel-airline.streamlit.app/

## Modules

| Module | Capabilities |
| --- | --- |
| Commercial Overview | Revenue, bookings, passenger volumes, route and channel performance, period comparisons |
| Customer Intelligence | RFM segmentation, repeat purchase behaviour, historical customer value and segment analysis |
| Distribution Economics | Channel cost modelling, direct-channel migration, acquisition costs and sensitivity analysis |
| Network Economics | ASK, RPK, load factor, yield, RASK, CASK, route contribution and break-even analysis |

## Data

The commercial dataset contains 500 fictional bookings across
249 customers, 12 directional routes and four distribution channels.

Booking dates cover January to December 2025.

The network economics module uses a separate synthetic operational
dataset containing six directional routes. It is not reconciled
to the commercial booking dataset.

The original booking dataset was developed in the
[Airline Customer Analytics project](https://github.com/aashifrizwan/airline-customer-analytics).

## Technology Stack

- Python 3.12
- Pandas and NumPy
- Streamlit
- Plotly
- Pytest
- Git and GitHub
- Streamlit Community Cloud

## Architecture

    Streamlit application
            |
       Application pages
            |
       Analytical engines
            |
       Synthetic CSV datasets

The application separates interface logic from analytical
calculations, allowing the commercial engines to be tested
independently of the frontend.

## Local Development

Clone the repository:

    git clone https://github.com/aashifrizwan/aerointel.git
    cd aerointel

Create and activate a virtual environment:

    python3.12 -m venv .venv
    source .venv/bin/activate

Install dependencies:

    python -m pip install -r requirements.txt

Run the application:

    python -m streamlit run app.py

## Testing

    python -m pytest tests/ -v

The test suite covers data integrity, commercial calculations,
revenue reconciliation, customer segmentation, distribution
scenarios, network economics and application integration.

## Documentation

- [System architecture](docs/ARCHITECTURE.md)
- [Data dictionary](docs/DATA_DICTIONARY.md)

## Limitations

- All data is fictional and intended for educational use.
- Historical customer revenue is not predicted lifetime value.
- Booking revenue is not necessarily recognised accounting revenue.
- Distribution costs are configurable modelling assumptions.
- Route operating contribution is not fully allocated airline profit.
- Scenario modelling does not estimate causal effects or demand elasticity.
- Predictive analytics and operational airline integrations are not implemented.

## Roadmap

- Relational database integration.
- Expanded synthetic datasets.
- Demand forecasting and model evaluation.
- Ancillary purchase propensity modelling.
- Integration with the AeroCloud airline technology project.

## Author

Aashif Rizwan

Developed as an independent portfolio project exploring the
intersection of airline commercial strategy, digital commerce,
data analytics and software engineering.
