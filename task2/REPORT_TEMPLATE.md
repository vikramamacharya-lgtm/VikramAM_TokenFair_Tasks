# Phone benchmark report

## 1. Device and setup

| Item | Value |
| --- | --- |
| Phone | Redmi Note 10 Lite |
| Android version/build | Android 12 / SKQ1.211019.001 |
| Chipset | Fill from device info |
| Total RAM / free storage | 8 GB / fill in |
| Battery, power mode, charging | Fill in |
| Room temperature feel | Cool / warm (fill in) |
| llama.cpp commit | Fill from `git rev-parse --short HEAD` |
| Model file sizes | Fill from `ls -lh` |

## 2. Results

Insert or summarize `results/summary.csv`. State how many repeats were run and report mean and range.

## 3. Charts

Add `results/decode_by_threads.png` and `results/peak_ram.png`.

## 4. English vs Hindi

Insert values from `results/language_comparison.csv`. Explain how token count and TTFT differ under the same conditions.

## 5. Heat test

List all five repeats, observed speed changes, and phone temperature observations.

## 6. Analysis

Answer using your results:

1. Which thread count gives the best decode speed, and why might extra threads stop helping?
2. How much faster and smaller is Q4_K_M than Q8_0 on this phone?
3. Is prefill or decode faster per token?
4. Is this phone more limited by speed or memory for this model?
5. How much longer is the Hindi prompt's TTFT than English?
6. What might the measured results mean for a 50-token keyboard rewrite?

## 7. Limitations

Describe phone conditions, heat, measurement noise, and anything that could affect the results.

## AI assistance

Describe any AI help used while learning, writing, or debugging.
