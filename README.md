# Options Greeks Visualizer

Interactive Streamlit app showing how an option's price and Greeks react to each Black-Scholes input.

**Live app:** https://greeks-app-kilianvoillaume.streamlit.app/

## Overview

The app prices European calls and puts with the Black-Scholes model (continuous dividend yield) and plots Delta, Gamma, Theta, Vega and Rho against any one input while the others stay fixed. It is meant to build intuition on option sensitivities, e.g. why gamma peaks at the money or how theta accelerates into expiry.

## Features

- Price and Greeks for the current parameter set
- Sensitivity charts against spot, strike, time to expiry, rate, volatility or dividend yield
- Choice of which Greeks to display, with the current value marked on each chart
- Short reference section on each Greek

## Conventions

| Greek | Unit |
|-------|------|
| Delta | change in price per $1 move in spot |
| Gamma | change in delta per $1 move in spot |
| Theta | change in price per calendar day |
| Vega  | change in price per 1% move in volatility |
| Rho   | change in price per 1% move in rates |

## Run locally

```bash
pip install -r requirements.txt
streamlit run Greeks_Streamlit.py
```

## Possible extensions

- Stochastic volatility models (Heston, SABR)
- Aggregate Greeks for a portfolio of options
- Market implied volatilities instead of a flat input

---

For educational purposes only. Not investment advice.
