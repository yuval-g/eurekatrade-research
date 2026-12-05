# EurekaTrade research portfolio

> This portfolio is an AI-generated summary of research from the full EurekaTrade project.

**Can an AI model beat a simple stock forecast?** It looked promising on two stocks. When we tested 11 stocks, simpler methods made smaller errors.

We tested forecasts for **1, 5, and 20 trading days** ahead. These results come from past market data and measure how far the forecasts missed.

## What won?

![Dot chart of five-day forecast errors across eleven stocks. Damped ETS scored 97.4, historical drift 99.0, TimesFM 3 with joint ETF forecasts 106.5, and TimesFM 3 with market data 108.2. The unchanged-price baseline is 100. Lower is better.](figures/five-day-errors.png)

**How to read the scores.** A score of **100** matches a forecast that the price stays the same. **97.4** means **2.6% less error**. Each stock counts equally.

| Forecast method | 1 day | 5 days | 20 days |
| --- | ---: | ---: | ---: |
| Price stays the same | 100.0 | 100.0 | 100.0 |
| Historical drift | **97.1** | 99.0 | **94.9** |
| Damped smoothing (ETS) | 98.8 | **97.4** | 95.8 |
| TimesFM 3 with market data | 105.8 | 108.2 | 121.7 |
| TimesFM 3 forecasting the stock and ETFs together | 108.4 | 106.5 | 121.2 |

**Historical drift** extends the stock's average past move. **Damped smoothing** follows a recent trend, then lets that trend fade. **ETFs** are funds that can track groups of stocks. TimesFM 3 is an AI model that forecasts values over time.

## What changed after the test?

- **We kept simple forecasts in the next test.** They gave the AI model a stronger baseline to beat.
- **We checked what the model could know on each date.** A list of related companies made later can change what an old forecast appears to know.
- **We counted training updates.** Ten passes through the data led to just ten updates to the model's internal numbers.
- **We set the testing rules before opening new results.** A later tool checks data dates and locks the model choice before the final test. A completed test on new market data is still open.

[See the experiments and how the checks work](EXPERIMENTS.md)

## Try it in Python

**TimesFM 3 was used in the original research.** This Python example only scores made-up forecasts. It shows how a forecast can win the practice round and lose the final test.

```bash
python3 evaluation_example.py
```

The example runs with standard Python and can be read on its own. [Open the example](evaluation_example.py)
