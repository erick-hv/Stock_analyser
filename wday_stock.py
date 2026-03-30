# FIXED VERSION (NO ERRORS)

import yfinance as yf
import pandas as pd
import numpy as np

print("Starting analysis...")

# ---------------------------
# 1. LOAD DATA
# ---------------------------
ticker = "WDAY"
df = yf.download(ticker, period="2y")

if df.empty:
    print("Error: No data downloaded.")
    exit()

print("Data loaded.")

# 🔥 FIX: Flatten columns (yfinance bug fix)
df.columns = df.columns.get_level_values(0)

# ---------------------------
# 2. INDICATORS
# ---------------------------
df['MA50'] = df['Close'].rolling(50).mean()
df['MA200'] = df['Close'].rolling(200).mean()

# RSI
delta = df['Close'].diff()
gain = (delta.where(delta > 0, 0)).rolling(14).mean()
loss = (-delta.where(delta < 0, 0)).rolling(14).mean()

rs = gain / loss
df['RSI'] = 100 - (100 / (1 + rs))

# Volatility
df['Returns'] = df['Close'].pct_change()
df['Volatility'] = df['Returns'].rolling(20).std()

# 🔥 FIX: Drop NaNs properly
df = df.dropna()

# ---------------------------
# 3. SIMPLE PREDICTION
# ---------------------------
last_5 = df['Close'].tail(5)

if len(last_5) < 5:
    print("Not enough data for prediction.")
    exit()

trend = np.mean(np.diff(last_5.values))
predicted_price = float(df['Close'].iloc[-1] + trend)

# ---------------------------
# 4. SIGNAL ENGINE
# ---------------------------
latest = df.iloc[-1]

# 🔥 FORCE SCALARS (fix error)
rsi = float(latest['RSI'])
close = float(latest['Close'])
ma50 = float(latest['MA50'])
ma200 = float(latest['MA200'])
volatility = float(latest['Volatility'])

sell_score = 0
signals = []

# RSI
if rsi > 65:
    sell_score += 2
    signals.append("SELL: RSI high")

# Below MA50
if close < ma50:
    sell_score += 2
    signals.append("SELL: Below MA50")

# Below MA200
if close < ma200:
    sell_score += 3
    signals.append("STRONG SELL: Below MA200")

# Trend
if trend < 0:
    sell_score += 2
    signals.append("SELL: Downward trend")

# Prediction
if predicted_price < close:
    sell_score += 3
    signals.append("STRONG SELL: Predicted drop")

# Volatility
if volatility > df['Volatility'].mean():
    sell_score += 1
    signals.append("RISK: High volatility")

# ---------------------------
# 5. DECISION
# ---------------------------
if sell_score >= 8:
    decision = "STRONG SELL"
elif sell_score >= 5:
    decision = "SELL"
elif sell_score >= 3:
    decision = "REDUCE POSITION"
else:
    decision = "HOLD"

# ---------------------------
# 6. OUTPUT
# ---------------------------
print("\n===== RESULTS =====")
print(f"Current Price: {close:.2f}")
print(f"Predicted Next Price: {predicted_price:.2f}")

print("\nSignals:")
for s in signals:
    print("-", s)

print(f"\nSELL SCORE: {sell_score}")
print(f"FINAL DECISION: {decision}")