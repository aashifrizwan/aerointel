# Data Dictionary

All records in AeroIntel are synthetic.

## Booking Dataset

File: data/raw/airline_bookings.csv

Grain: one record per booking.

| Field | Definition |
| --- | --- |
| booking_id | Unique booking identifier |
| customer_id | Synthetic customer identifier |
| booking_date | Date on which the booking was created |
| departure_date | Recorded itinerary departure date |
| origin | Origin airport IATA code |
| destination | Destination airport IATA code |
| route | Directional origin-destination identifier |
| booking_channel | Website, Mobile App, Online Travel Agency or Travel Agent |
| trip_type | One-way or return |
| customer_type | Synthetic customer classification |
| loyalty_tier | Loyalty membership classification at booking level |
| passengers | Number of booked passengers |
| base_fare_sar | Total booking-level base fare amount |
| ancillary_revenue_sar | Total booking-level ancillary revenue |
| total_revenue_sar | Base fare plus ancillary revenue |
| lead_time_days | Days between booking and departure |
| repeat_customer | Original synthetic repeat-customer flag |
| lead_time_band | Grouped booking lead-time classification |

The customer intelligence module derives repeat behaviour
from observed bookings instead of relying on the supplied flag.

## Flight Operations Dataset

File: data/raw/flight_operations.csv

Grain: one directional route per illustrative operating period.

| Field | Definition |
| --- | --- |
| route | Directional route identifier |
| aircraft_type | Modelled aircraft type |
| seats_per_flight | Available seats on each flight |
| distance_km | Assumed sector distance |
| flights | Flights operated during the period |
| passengers | Modelled revenue passengers carried |
| average_fare_sar | Average fare per revenue passenger |
| ancillary_per_passenger_sar | Average ancillary revenue per passenger |
| fuel_cost_per_flight_sar | Assumed fuel expense per flight |
| nonfuel_cost_per_flight_sar | Other modelled flight-level operating expenses |
| variable_cost_per_passenger_sar | Variable operating expense per carried passenger |

## Commercial Metric Definitions

| Metric | Calculation |
| --- | --- |
| Average booking value | Booking revenue / distinct bookings |
| Revenue per passenger | Booking revenue / booked passengers |
| Ancillary revenue per passenger | Ancillary revenue / booked passengers |
| Direct booking share | Website and mobile app bookings / all bookings |
| Observed repeat customer share | Customers with multiple bookings / unique customers |
| Historical customer value | Sum of observed customer booking revenue |
| ASK | Available seats multiplied by sector distance |
| RPK | Revenue passengers multiplied by sector distance |
| Load factor | RPK / ASK |
| Passenger yield | Passenger fare revenue / RPK |
| RASK | Modelled total revenue / ASK |
| CASK | Modelled operating costs / ASK |
| Operating contribution | Modelled revenue minus operating costs |

## Customer Segmentation

Recency is measured against the selected analysis date.
Bookings on or after that date are excluded.

| Segment | Rule |
| --- | --- |
| Dormant | Recency of at least 180 days |
| Champions | Recency of 90 days or less, at least three bookings, revenue at or above the portfolio's 75th percentile |
| Active repeat | Recency of 90 days or less and at least two bookings, excluding Champions |
| Recent single-booking | One booking within the preceding 30 days |
| At-risk repeat | Multiple bookings and recency between 91 and 179 days |
| Occasional | Remaining observed customers |

Thresholds are illustrative business rules, not validated
airline customer retention benchmarks.

## Distribution Economics

Distribution costs are calculated using configurable percentage
fees and fixed booking-level costs.

Migration scenarios assume unchanged total demand and booking value.
Incremental acquisition and implementation expenses are deducted
from gross distribution savings.

## Route Break-even Model

Break-even load factor is calculated as fixed flight operating
costs divided by the product of available seats and contribution
per passenger.

Contribution per passenger equals average fare plus ancillary
revenue minus variable passenger operating cost.

Values above 100 percent indicate that break-even is
unattainable under the specified assumptions.

If contribution per passenger is not positive, the engine
does not return a conventional break-even load factor.

## Data Limitations

The booking and operational datasets are independent simulations.
They cannot be combined into a reconciled airline financial
statement.

No actual flynas customer, commercial or operational data
is included.
