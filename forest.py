import ccxt
import numpy as np  
from manim import *
import os
import time
import argparse
import logging
print("Forex trading bot by Mylo_the_king")
# Configure logging for error handling and diagnostics
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# Function to fetch forex data from CCXT exchanges
def fetch_forex_data(pair, interval, limit):
    logging.info(f"[fetch_forex_data] Called with pair={pair}, interval={interval}, limit={limit}")
    exchanges = ['binance', 'kraken', 'coinbase', 'bitfinex', 'bitstamp', 'gemini', 'poloniex', 'bittrex']
    data = {}

    for exchange_name in exchanges:
        try:
            logging.info(f"[fetch_forex_data] Fetching data from {exchange_name}...")
            exchange = getattr(ccxt, exchange_name)()
            ohlcv = exchange.fetch_ohlcv(pair, timeframe=interval, limit=limit)
            data[exchange_name] = ohlcv
            logging.info(f"[fetch_forex_data] Successfully fetched data from {exchange_name}.")
        except Exception as e:
            logging.error(f"[fetch_forex_data] Failed to fetch data from {exchange_name}: {str(e)}")

    return data

# Function to analyze data and return buy/sell recommendation
def buy_sell_recommendation(data):
    logging.info(f"[buy_sell_recommendation] Called with data length: {len(data)}")

    closes = [entry[4] for entry in data]  # Closing prices (OHLCV)

    if len(closes) < 200:
        logging.warning("[buy_sell_recommendation] Not enough data points for MA calculation.")
        return "HOLD", "Insufficient data"

    closes = np.array(closes)
    short_ma = closes[-50:].mean()
    long_ma = closes[-200:].mean()

    logging.debug(f"[buy_sell_recommendation] short_ma={short_ma}, long_ma={long_ma}")

    if short_ma > long_ma:
        logging.info("[buy_sell_recommendation] Signal: BUY")
        return "BUY", "Hold for 1 hour"
    elif short_ma < long_ma:
        logging.info("[buy_sell_recommendation] Signal: SELL")
        return "SELL", "Hold for 1 hour"
    else:
        logging.info("[buy_sell_recommendation] Signal: HOLD")
        return "HOLD", "No clear signal"

# Function to generate forex candlestick chart using Manim
class ForexChart(Scene):
    def construct(self):
        logging.info("[ForexChart] Manim scene started for chart rendering.")

        ohlcv = [
            [1, 2, 3, 0.5],
            [2, 1, 3, 0.5],
            [1.5, 2.5, 3, 1],
            [2, 1.2, 2.8, 1.1],
        ]

        axes = Axes(
            x_range=[0, len(ohlcv)], y_range=[0, 3],
            axis_config={"color": BLUE}
        )

        for i, (open_price, close_price, high_price, low_price) in enumerate(ohlcv):
            color = GREEN if close_price > open_price else RED
            body = Rectangle(
                width=0.1, height=abs(close_price - open_price),
                color=color, fill_color=color, fill_opacity=1
            ).shift(RIGHT * i + DOWN * min(open_price, close_price))

            wick = Line(
                start=axes.c2p(i, low_price), end=axes.c2p(i, high_price),
                color=color
            )

            self.add(body, wick)

        self.wait(2)
        logging.info("[ForexChart] Chart animation rendered.")

def plot_chart():
    logging.info("[plot_chart] Attempting to render chart with Manim...")
    try:
        scene = ForexChart()
        scene.render()
        logging.info("[plot_chart] Manim chart generated successfully.")
    except Exception as e:
        logging.error(f"[plot_chart] Failed to generate Manim chart: {str(e)}")

def main():
    logging.info("[main] Script execution started.")
    parser = argparse.ArgumentParser(description="Forest Trading Bot")
    parser.add_argument('--pair', type=str, required=True, help="Forex pair to trade (e.g. 'GBP/USD')")
    parser.add_argument('--interval', type=str, default='1h', help="Time interval for the data (e.g. '1h', '1d')")
    parser.add_argument('--limit', type=int, default=250, help="Limit of data points to fetch")
    parser.add_argument('--chart', action='store_true', help="Generate chart using Manim")
    parser.add_argument('--no-verbose', action='store_true', help="Suppress verbose output")
    parser.add_argument('--screenshot', action='store_true', help="Save chart as a screenshot")
    parser.add_argument('--give-prediction', action='store_true', help="Show prediction result")
    args = parser.parse_args()

    try:
        data = fetch_forex_data(args.pair, args.interval, args.limit)

        if not data:
            logging.error("[main] No data fetched from any exchange.")
            return

        results = {}
        for exchange, ohlcv in data.items():
            action, duration = buy_sell_recommendation(ohlcv)
            results[exchange] = action

        if args.give_prediction:
            logging.info("\n+----------------+--------------------+")
            logging.info("| Exchange       | Recommendation     |")
            logging.info("+----------------+--------------------+")
            for exchange, action in results.items():
                logging.info(f"| {exchange:<14} | {action:<18} |")
            logging.info("+----------------+--------------------+")

            total = {'BUY': 0, 'SELL': 0, 'HOLD': 0}
            for act in results.values():
                if act in total:
                    total[act] += 1

            majority = max(total, key=total.get)

            logging.info("\n+------------------------------+")
            logging.info(f"| Final Recommendation: {majority:<6} |")
            logging.info("+------------------------------+\n")

        if args.chart:
            plot_chart()

        if args.screenshot:
            logging.info("[main] Saving screenshot of the chart.")

    except Exception as e:
        logging.error(f"[main] An unexpected error occurred: {str(e)}")

if __name__ == '__main__':
    main()

# === APPEND START ===
# Extra Forex APIs: OANDA, FXCM, AlphaVantage
# Add your real API keys.

import oandapyV20
import oandapyV20.endpoints.instruments as instruments
import fxcmpy
import requests

def fetch_oanda(pair, interval, limit):
    logging.info(f"[fetch_oanda] Fetching {pair} from OANDA...")
    client = oandapyV20.API(access_token='YOUR_OANDA_API_KEY')
    params = {
        "granularity": interval,
        "count": limit
    }
    r = instruments.InstrumentsCandles(instrument=pair.replace('/', '_'), params=params)
    client.request(r)
    candles = r.response['candles']
    ohlcv = []
    for c in candles:
        mid = c['mid']
        ohlcv.append([
            float(mid['o']),
            float(mid['h']),
            float(mid['l']),
            float(mid['c']),
            float(c['volume'])
        ])
    return ohlcv

def fetch_fxcm(pair, interval, limit):
    logging.info(f"[fetch_fxcm] Fetching {pair} from FXCM...")
    con = fxcmpy.fxcmpy(access_token='YOUR_FXCM_API_KEY', log_level='error')
    df = con.get_candles(pair, period=interval, number=limit)
    ohlcv = df[['bidopen', 'bidhigh', 'bidlow', 'bidclose', 'tickqty']].values.tolist()
    con.close()
    return ohlcv

def fetch_alphavantage(pair, interval, limit):
    logging.info(f"[fetch_alphavantage] Fetching {pair} from AlphaVantage...")
    key = 'YOUR_ALPHA_VANTAGE_API_KEY'
    url = f"https://www.alphavantage.co/query?function=FX_INTRADAY&from_symbol={pair.split('/')[0]}&to_symbol={pair.split('/')[1]}&interval={interval}&apikey={key}"
    r = requests.get(url)
    data = r.json()
    ohlcv = []
    for timestamp in sorted(data['Time Series FX (' + interval + ')'].keys()):
        d = data['Time Series FX (' + interval + ')'][timestamp]
        ohlcv.append([
            float(d['1. open']),
            float(d['2. high']),
            float(d['3. low']),
            float(d['4. close']),
            0  # volume not provided
        ])
    return ohlcv[-limit:]

def fetch_extra_sources(pair, interval, limit):
    results = {}
    try:
        results['oanda'] = fetch_oanda(pair, interval, limit)
    except Exception as e:
        logging.warning(f"OANDA failed: {e}")
    try:
        results['fxcm'] = fetch_fxcm(pair, interval, limit)
    except Exception as e:
        logging.warning(f"FXCM failed: {e}")
    try:
        results['alphavantage'] = fetch_alphavantage(pair, interval.replace('h','min'), limit)
    except Exception as e:
        logging.warning(f"AlphaVantage failed: {e}")
    return results

# === APPEND END ===
