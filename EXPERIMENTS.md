# How we tested the forecasts

We started with two stocks, expanded to 11, and used what we learned to design a harder test. The market experiments below were run in November 2026.

## 1. Start with two stocks

We tested TimesFM 3 with different inputs. On ClearOne (CLRO), we changed the data fed to the model. On Micron (MU), we also changed the list of related stocks.

| Test | Five-day error score | What we learned |
| --- | ---: | --- |
| CLRO with related stocks | 86.9 | Market data alone scored 87.1. Adding related stocks barely changed the result. |
| MU forecasting the stock and ETFs together | 95.4 → 94.1 | The score changed when we updated the list of related stocks. |
| MU with ETFs and VIX | 94.5 → 94.5 | This forecast used the same inputs both times. Its score stayed the same. VIX tracks how much the market expects prices to move. |

**100 means the same error as “price stays the same.” Lower is better.**

CLRO had **10** forecast dates and MU had **34**. Both used up to 512 past trading days for each forecast. The MU rerun kept the forecast dates and model settings fixed. Both lists of related stocks came from a later date than the forecasts being replayed, so this checked how the inputs changed the result. The value of those lists in a real-time test is still open.

We compared 15 other model setups, including Chronos, Timestral, tree models, and statistical models. TimesFM 3 had the smallest five-day error on both stocks. The uncertainty around both scores was wide enough that unchanged price could still be just as good.

## 2. Test more stocks

We tested **11 US stocks**, using 192 past trading days at a time. We made a new forecast every 10 trading days, so some 20-day forecasts covered the same dates. We lined up prices, trading volume, and market data with the dates we were replaying. We kept current news out of this test.

| Check | Result |
| --- | --- |
| Which method missed by the least? | Historical drift led at 1 and 20 days. Damped smoothing (ETS) led at 5 days. |
| Which method scored best for the range of possible outcomes at 5 days? | Historical drift. A model can give a better range even if its single best guess is farther off. |
| What if we drop the stock with the shortest history? | Smoothing still won at 5 days. The winners changed at 1 and 20 days. Ten stocks had 19 forecast dates. The shortest series had 5. |

We scored the average size of each miss, ignoring whether the forecast was too high or too low. We measured the error in **log returns**, a way to measure price changes that lets daily moves add up over time. We compared each method with the unchanged-price forecast for each stock, then averaged the scores across stocks.

These results come from a small US sample. We used price history that may have been adjusted after the forecast dates. The AI models' training dates were unknown, so they may have seen some of the same data. The experiments measured forecast error. Trading costs and profits were outside their scope.

## 3. Find out why results changed

| What we checked | What we found |
| --- | --- |
| Scale of the input data | Some neural models had large errors. We reran three with their inputs scaled separately for each window of past data. We used the same dates for both runs. |
| How much training actually happened | A neural model saw 109 overlapping pieces of price history per fit. Only one full group of 64 was used each pass. After 10 passes, the model had updated its settings just 10 times. |
| How much data the tree models had | The five-day tree models used 83 training examples with known outcomes and 37 input fields. |
| Whether a small AI add-on helped smoothing | We tried six mixes with 90% smoothing and 10% from another model. Extra Trees cut error by about 0.61% and N-HiTS by 0.44% compared with smoothing alone. We chose those two after seeing the results, so they still need a fresh test. |

## 4. Make forecasts before seeing the outcomes

For a separate run, we read **55 articles** about the 11 stocks. The news helped us choose which related stocks to use. The model then used those stocks' price history. For each link, we kept the exact words and the version of the article they came from.

The price data ended on **October 30, 2026**. We fixed the news and other inputs on **November 2, 2026**. That is the date we use for the forecasts. The forward run has no accuracy score in this portfolio.

## 5. Set the rules for a fair test

The market experiments above came before these stricter checks. The last step still needs a completed test on new market data.

```mermaid
flowchart TD
    accTitle: How to test a forecast fairly
    accDescr: Check what was known at the time, compare methods, lock your choices, and score both methods on later dates.
    A["Check what was known on each date"] --> B["Compare methods in a practice round"]
    B --> C["Lock the model and baseline"]
    C --> D["Score both on later dates"]
```

| Rule | Why it matters |
| --- | --- |
| Record when each input first became available. Skip inputs that arrived too late. | A forecast should use only what someone could know when they made it. |
| Keep all stocks from the same date together. Use an official trading calendar. | This keeps the sample on a clear timeline, even if one stock is missing data. |
| Wait until an outcome is known. Keep practice outcomes that arrive during the final test out of model choice. | A five-day forecast takes at least five trading days to check. Its result could arrive after the next round starts. |
| Keep some stocks out of the practice round. Save the chosen model, the simple baseline, and a record of their exact inputs. | The final test can include unfamiliar stocks, and another person can check what was decided before it began. |
| Score both methods on the same stocks and dates. Check the size of the misses and how often the real outcome fell inside the expected range. | A fair comparison gives each method the same cases. Keeping nearby dates together helps when their forecast periods overlap. |

## See the idea with made-up data

TimesFM 3 was run in the original market experiments above. The chart and Python script in this section use only made-up forecasts to show how the scoring works.

![Line chart using made-up data for two stocks. The made-up model forecast's error score rises from 7.5 in the practice round to 200 in the final test. Historical drift stays at 35, and unchanged price stays at 100. Lower is better.](figures/practice-vs-final.png)

The made-up model forecast beats historical drift in the practice round. It loses in the final test, where it points the wrong way. The example drops late inputs and outcomes that have yet to arrive. [Read or run the Python example](evaluation_example.py)

## A possible task for a research agent

Give an AI research agent a fixed set of past data and a limit on how many experiments it can run. Ask it to propose a change, compare it with a simple forecast on the same cases, and explain where it helped or failed. A separate checker can reject late data and confirm that the model was locked before the final results arrived.

A trading version would also need rules for fees, how much can be bought or sold, and what price an order actually gets.
