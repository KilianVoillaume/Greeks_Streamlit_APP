import matplotlib.pyplot as plt
import numpy as np
import streamlit as st
from scipy.stats import norm

st.set_page_config(page_title="Options Greeks Visualizer", layout="wide")


# ----- Black-Scholes -----

def d1_d2(S, K, T, r, sigma, q):
    d1 = (np.log(S / K) + (r - q + 0.5 * sigma**2) * T) / (sigma * np.sqrt(T))
    return d1, d1 - sigma * np.sqrt(T)


def price_and_greeks(option_type, S, K, T, r, sigma, q):
    """Price and Greeks with continuous dividend yield. Works on scalars or arrays.
    Theta is per day, Vega and Rho per 1% move."""
    d1, d2 = d1_d2(S, K, T, r, sigma, q)
    sign = 1 if option_type == "Call" else -1
    disc_q, disc_r = np.exp(-q * T), np.exp(-r * T)

    price = sign * (S * disc_q * norm.cdf(sign * d1) - K * disc_r * norm.cdf(sign * d2))
    theta = (
        -S * sigma * disc_q * norm.pdf(d1) / (2 * np.sqrt(T))
        - sign * r * K * disc_r * norm.cdf(sign * d2)
        + sign * q * S * disc_q * norm.cdf(sign * d1)
    ) / 365

    return {
        "Price": price,
        "Delta": sign * disc_q * norm.cdf(sign * d1),
        "Gamma": disc_q * norm.pdf(d1) / (S * sigma * np.sqrt(T)),
        "Theta": theta,
        "Vega": S * disc_q * np.sqrt(T) * norm.pdf(d1) / 100,
        "Rho": sign * K * T * disc_r * norm.cdf(sign * d2) / 100,
    }


# ----- Sidebar -----

st.title("Options Greeks Visualizer")
st.markdown(
    "How the option price and its Greeks (Delta, Gamma, Theta, Vega, Rho) react to "
    "the spot, strike, time to expiry, interest rate, volatility and dividend yield."
)

st.sidebar.header("Input Parameters")
st.sidebar.markdown(
    "**Created by** [Kilian Voillaume](https://www.linkedin.com/in/kilian-voillaume/)"
)

option_type = st.sidebar.selectbox("Option Type", ["Call", "Put"])

# -- Inputs (sliders in display units, converted to decimals / years) --
inputs = {
    "S": st.sidebar.slider("Stock Price ($)", 50.0, 150.0, 100.0, 1.0),
    "K": st.sidebar.slider("Strike Price ($)", 50.0, 150.0, 100.0, 1.0),
    "T": st.sidebar.slider("Time to Expiration (Days)", 1, 365, 30, 1) / 365,
    "r": st.sidebar.slider("Risk-Free Interest Rate (%)", 0.0, 10.0, 5.0, 0.25) / 100,
    "sigma": st.sidebar.slider("Volatility (%)", 5.0, 100.0, 20.0, 1.0) / 100,
    "q": st.sidebar.slider("Dividend Yield (%)", 0.0, 10.0, 2.0, 0.25) / 100,
}


# ----- Current values -----

st.header("Current Option Values")
current = price_and_greeks(option_type, **inputs)
labels = {
    "Price": f"${current['Price']:.2f}",
    "Delta": f"{current['Delta']:.4f}",
    "Gamma": f"{current['Gamma']:.4f}",
    "Theta": f"${current['Theta']:.4f}/day",
    "Vega": f"${current['Vega']:.4f}",
    "Rho": f"${current['Rho']:.4f}",
}
for col, (name, value) in zip(st.columns(6), labels.items()):
    col.metric(name, value)


# ----- Sensitivity charts -----

st.header("Greeks Visualization")

# -- Parameter to vary: (input key, axis label, min, max, display unit -> model unit) --
PARAMS = {
    "Stock Price": ("S", "Stock Price ($)", 50, 150, 1),
    "Strike Price": ("K", "Strike Price ($)", 50, 150, 1),
    "Time to Expiration": ("T", "Time to Expiration (Days)", 1, 365, 365),
    "Interest Rate": ("r", "Interest Rate (%)", 0, 10, 100),
    "Volatility": ("sigma", "Volatility (%)", 5, 100, 100),
    "Dividend Yield": ("q", "Dividend Yield (%)", 0, 10, 100),
}
Y_LABELS = {
    "Price": "Price ($)", "Delta": "Delta", "Gamma": "Gamma",
    "Theta": "Theta ($/day)", "Vega": "Vega ($/1% vol)", "Rho": "Rho ($/1% rate)",
}
COLORS = {
    "Price": "blue", "Delta": "green", "Gamma": "red",
    "Theta": "purple", "Vega": "orange", "Rho": "brown",
}

param = st.selectbox("Select Parameter to Visualize Against", list(PARAMS))
key, x_label, lo, hi, scale = PARAMS[param]
x = np.linspace(lo, hi, 100)
curves = price_and_greeks(option_type, **{**inputs, key: x / scale})

st.subheader(f"Effect of {param} on Option Price and Greeks")
selected = st.multiselect(
    "Select Greeks to Display", list(Y_LABELS), default=["Delta", "Gamma", "Theta"]
)

# -- One chart per selected Greek, three per row --
if not selected:
    st.warning("Please select at least one Greek to display.")
else:
    cols = st.columns(3)
    for i, greek in enumerate(selected):
        with cols[i % 3]:
            fig, ax = plt.subplots(figsize=(4, 3))
            ax.plot(x, curves[greek], color=COLORS[greek])
            ax.axvline(inputs[key] * scale, color="r", linestyle="--", alpha=0.5)
            ax.set(xlabel=x_label, ylabel=Y_LABELS[greek], title=f"{option_type} Option: {greek}")
            ax.grid(True)
            fig.tight_layout()
            st.pyplot(fig)
            plt.close(fig)


# ----- Reference -----

st.header("Understanding the Greeks")

st.subheader("Delta")
st.write("""
**Delta** is the change in option price for a $1 move in the underlying.
- Calls range from 0 to 1, puts from -1 to 0 (both scaled by the dividend discount factor).
- At-the-money options have a delta close to 0.5 (calls) or -0.5 (puts).
""")

st.subheader("Gamma")
st.write("""
**Gamma** is the change in delta for a $1 move in the underlying.
- High gamma means delta moves quickly with the spot.
- Gamma peaks at the money and falls as the option moves deep in or out of the money.
""")

st.subheader("Theta")
st.write("""
**Theta** is the daily loss of value due to time decay.
- Usually negative for both calls and puts.
- It becomes more negative as expiry approaches, especially at the money.
""")

st.subheader("Vega")
st.write("""
**Vega** is the change in price for a 1% move in implied volatility.
- It is highest for at-the-money options with long maturities.
""")

st.subheader("Rho")
st.write("""
**Rho** is the change in price for a 1% move in interest rates.
- Positive for calls, negative for puts.
""")
