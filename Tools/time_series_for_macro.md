# Proper macro time-series regression (single-equation / “OLS-style”)
A practical, *macro-aware* checklist for building a regression that is (a) not leaking information, (b) statistically defensible for time series, and (c) evaluated honestly out-of-sample.

> Scope: single-equation regressions (often ARDL/ECM style) used for forecasting/nowcasting or “model-based decomposition”.  
> Non-scope: full structural macro models, DSGEs, and deep ML pipelines.

---

## Checklist (high-level)

| Stage | What you do | Typical tests / diagnostics | What can go wrong (macro-specific) | What you do about it |
|---|---|---|---|---|
| 0) Define the target | Choose horizon, transformation, and objective (nowcast vs 1–4Q ahead; level vs growth; real vs nominal) | Compare to naive benchmarks; define loss (RMSE/MAE; directional; tail risk) | You solve the wrong problem (wrong horizon/transform/benchmark) | Write target + horizon + loss up front; lock evaluation protocol before modeling |
| 1) Build **real-time** data | Use vintages; respect publication lags; align to the *information set* at each forecast date | “As-of” timestamp checks; release-calendar alignment; vintage pulls | Look-ahead bias from revisions; misaligned release timing | Use ALFRED/vintage data; build features only from data available at the time |
| 2) Clean + standardize series | Units/levels; deflators; per-capita; SA vs NSA; frequency alignment | Visual inspection; summary stats; transform log | Mixing SA/NSA, nominal/real, different base years; discontinuities | Standardize transforms (e.g., logs, YoY, QoQ SAAR); document all transforms |
| 3) Seasonal adjustment (if needed) | Ensure seasonality handled consistently | X-13ARIMA-SEATS (or trusted provider SA) | Spurious predictability from seasonality/holidays | Use X-13ARIMA-SEATS or consistent provider SA; avoid mixing SA rules |
| 4) Plot first | Plot series, diffs, and candidate predictors; inspect “obvious breaks” | Rolling mean/variance; ACF/PACF | Hidden regime shifts (e.g., pre/post policy regime; COVID) | Flag candidate break windows; plan formal stability tests |
| 5) Stationarity / integration order | Decide levels vs differences vs ECM/ARDL | ADF, PP (unit root null); KPSS (stationarity null) | Spurious regression in trending levels | Difference/detrend; or use cointegration/ECM when theory supports levels |
| 6) Cointegration (if using levels) | If variables are I(1), test cointegration before levels regression | Engle–Granger; Johansen; then ECM logic | “Great t-stats” that are spurious | If cointegrated: ECM/VECM; if not: avoid levels regression |
| 7) Dynamics + lags | Add lags of y and X consistent with timing and economics | Lag selection via AIC/BIC; residual autocorrelation checks | Too many lags → overfit; too few → autocorrelated residuals | Keep parsimonious; use IC as a guide; prefer stable OOS results |
| 8) Estimation + correct inference | Estimate coefficients; get *time-series-valid* standard errors | HAC / Newey–West when serial corr/heterosk likely | Fake “significance” under serial correlation | Use HAC (Newey–West); be explicit about bandwidth choice |
| 9) Residual diagnostics | Check what the model failed to capture | Autocorr: BG / Ljung–Box; Heterosk: BP; ARCH-LM; Normality (if needed): JB | Residual autocorr; time-varying variance; fat tails | Re-specify dynamics; HAC/robust; consider volatility model if needed |
| 10) Functional form / nonlinearity | Test whether linear form is missing curvature/interactions | RESET; partial residual plots | State dependence (effects turn on/off) | Add transforms/interactions; consider threshold or regime-switching |
| 11) Outliers + influence | Identify leverage points and extreme shocks | Influence/leverage; robust fit comparisons | OLS dominated by crisis datapoints | Distinguish data errors vs genuine shocks; robust regression (Huber/LAD); shock dummies when justified |
| 12) Parameter stability | Verify coefficients aren’t drifting or breaking | CUSUM; Chow (known break); Bai–Perron (unknown multiple breaks) | Model works pre-event, fails post-event | Split sample; break dummies/interactions; rolling/TVP or regime models |
| 13) Regime dependence | Model “sometimes matters” predictors explicitly | Threshold regression; Markov switching; interactions with state variables | Ad hoc on/off rules that won’t hold OOS | Use explicit regime trigger (threshold) or latent state (Markov switching) |
| 14) Endogeneity / simultaneity | Decide if you’re forecasting or claiming causality | IV/2SLS; identification discipline | Macro variables move together; causal interpretation breaks | If causal: IV/structural approach. If forecast-only: say so and validate OOS |
| 15) Out-of-sample validation | Walk-forward backtest with *locked* protocol | Rolling/expanding windows; forecast metrics; DM test vs benchmarks | Data mining; unstable relationships | Use strict OOS; compare to simple baselines; DM tests for forecast comparisons |
| 16) Communicate honestly | Report economic and statistical significance + fragility | Sensitivity tables; scenario analysis; failure modes | Overclaiming from p-values | Make “what would change my mind” explicit; show stability and regime caveats |

---

## Two macro “non-negotiables”
1) **Real-time / vintage evaluation**  
If you evaluate forecasting models on revised data without accounting for release lags and revisions, you can materially overstate performance. ALFRED is designed to retrieve vintage observations and revision windows.

2) **Nonstationary levels require cointegration discipline**  
Regressing trending levels on trending levels can deliver apparently strong results that are spurious unless cointegration is handled properly.

---

## Decision rule: stay linear vs change the model
Use this as a *workflow trigger*, not a philosophical statement about “linearity”.

| Trigger | What it looks like | What it implies | Common next step |
|---|---|---|---|
| Serial correlation remains after reasonable lags | BG/Ljung–Box rejects; residual ACF persists | Misspecified dynamics | Add lags / distributed lags; consider ARDL |
| Instability / break evidence | CUSUM breaks; rolling betas drift; Bai–Perron finds breaks | Coefficients not constant | Break dummies/interactions; rolling/TVP; regime models |
| Clear state dependence | Predictor works only in some periods (e.g., “wealth effect” comes/goes) | Conditional effect by regime | Threshold regression; Markov switching; interaction with state variable |
| Misspecification / nonlinearity | RESET rejects; residual patterns vs fitted | Wrong functional form | Transforms/interactions; nonlinear or semi-parametric options |
| Outliers dominate | A few points drive sign/significance | Sensitivity to crises | Robust regression (Huber/LAD), or explicit shock modeling |

---

## Practical macro extras that often matter (and are easy to miss)

### A) Ragged-edge and mixed-frequency data
Macro forecasting often uses monthly indicators to forecast quarterly targets (GDP, consumption). Avoid “throwing away” data to align frequencies.

Options:
- **MIDAS regressions**: parsimonious mixed-frequency regression.
- **State space / dynamic factor models**: handle ragged-edge release patterns via Kalman filtering.

### B) Rolling-origin evaluation (time-series cross-validation)
Random train/test splits are invalid for time series. Use rolling/expanding windows and keep the forecast horizon consistent with the job.

### C) Reproducibility and leakage control
- Version your input data and your feature engineering.
- Log “as-of” dates, lags, and revisions.
- Pre-commit the evaluation protocol (rolling window design, hyperparameters, benchmark set).

### D) Interpretability in a PM setting
Even forecast-only models should answer:
- What is the marginal contribution of a predictor?
- How stable is that contribution?
- What breaks it (policy regime, zero lower bound, COVID-like shocks)?

---

## Cheat-sheet: common tests (what they’re for)
(*Not exhaustive; focus is on the regression workflow.*)

| Category | Test | Null hypothesis (H0) | Why you care |
|---|---|---|---|
| Unit roots | ADF | Unit root (nonstationary) | Decide differencing/ECM |
| Unit roots | PP | Unit root | Robust to some serial correlation/heterosk assumptions |
| Stationarity | KPSS | Stationary (around level/trend) | Complements ADF/PP (different null) |
| Cointegration | Engle–Granger | No cointegration | Validity of levels relationship |
| Cointegration (system) | Johansen | Cointegration rank = r | Multivariate cointegration |
| Autocorr in errors | Breusch–Godfrey | No serial correlation up to p | Valid inference / misspecified dynamics |
| Autocorr (portmanteau) | Ljung–Box | No autocorrelation up to h lags | Residual whiteness |
| Heteroskedasticity | Breusch–Pagan | Homoskedastic errors | Standard errors / inference |
| Conditional variance | ARCH-LM (Engle) | No ARCH effects | Volatility clustering in residuals |
| Normality (optional) | Jarque–Bera | Normal residuals | Mainly for certain inference assumptions |
| Functional form | Ramsey RESET | Model correctly specified (general) | Detect omitted nonlinearity |
| Known break | Chow | Same coefficients across subsamples | Structural break at known date |
| Unknown breaks | Bai–Perron | No multiple breaks | Multiple structural changes |
| Stability | CUSUM | Coefficients stable | Drift/break detection |
| Forecast comparison | Diebold–Mariano | Equal predictive accuracy | Is model A truly better than B? |

---

## Robust regression options (for “real shocks” and heavy tails)
When macro includes crisis datapoints, OLS can become fragile.

| Method | What it does | When it helps |
|---|---|---|
| **Huber M-estimator** | Quadratic loss near 0, linear in tails | Mild-to-moderate outliers / heavy tails |
| **LAD / median regression** | Minimizes absolute deviations (median fit) | Strong outliers; median-focused fit |
| **Quantile regression** | Models conditional quantiles | Tail-risk / asymmetry; stress cases |

---

## Suggested reading (opinionated but practical)

### “If you only read 2 books”
- James D. Hamilton — *Time Series Analysis* (deep macro time-series foundation)
- Walter Enders — *Applied Econometric Time Series* (applied workflow and intuition)

### Focused additions depending on gaps
- Durbin & Koopman — state space / Kalman filtering (TVP, nowcasting frameworks)
- Lütkepohl — multivariate VAR/cointegration systems
- Hyndman & Athanasopoulos — rolling-origin evaluation, forecasting practice

---

## References (primary sources and official docs)

### Real-time macro data (vintages / revisions)
- ALFRED (Archival FRED), St. Louis Fed — overview: https://alfred.stlouisfed.org/  
- ALFRED API docs (real-time periods & revisions): https://fred.stlouisfed.org/docs/api/fred/alfred.html  
- ALFRED download format help (real-time period start/end): https://alfred.stlouisfed.org/help/downloaddata  

### Seasonal adjustment
- U.S. Census Bureau: X-13ARIMA-SEATS program page: https://www.census.gov/data/software/x13as.html  
- X-13ARIMA-SEATS reference manual (PDF): https://www2.census.gov/software/x-13arima-seats/x13as/unix-linux/documentation/docx13ashtml.pdf  

### Unit root / stationarity
- Dickey, D.A. & Fuller, W.A. (1979). *JASA*: “Distribution of the Estimators for Autoregressive Time Series with a Unit Root.” https://www.jstor.org/stable/2286348  
- Phillips, P.C.B. & Perron, P. (1988). *Biometrika*: “Testing for a Unit Root in Time Series Regression.” https://www.jstor.org/stable/2336182  
- Kwiatkowski, D., Phillips, P.C.B., Schmidt, P., & Shin, Y. (1992). *Journal of Econometrics*: “How sure are we that economic time series have a unit root?” https://www.sciencedirect.com/science/article/pii/030440769290104Y  

### Cointegration / ECM
- Engle, R.F. & Granger, C.W.J. (1987). *Econometrica*: “Co-Integration and Error Correction: Representation, Estimation, and Testing.” https://www.jstor.org/stable/1913236  
- Johansen, S. (1988). *Journal of Economic Dynamics and Control*: “Statistical analysis of cointegration vectors.” https://www.sciencedirect.com/science/article/pii/0165188988900413  

### ARDL bounds testing
- Pesaran, M.H., Shin, Y., & Smith, R.J. (2001). *Journal of Applied Econometrics*: “Bounds testing approaches to the analysis of level relationships.” https://onlinelibrary.wiley.com/doi/10.1002/jae.616  

### HAC / robust inference
- Newey, W.K. & West, K.D. (1987). *Econometrica*: “A Simple, Positive Semi-definite, Heteroskedasticity and Autocorrelation Consistent Covariance Matrix.” PDF: https://www.ssc.wisc.edu/~kwest/publications/1980/A%20Simple%20PSD%20HAC%20Covariance%20Matrix.pdf  

### Diagnostics
- Breusch, T.S. & Pagan, A.R. (1979). *Econometrica*: “A Simple Test for Heteroskedasticity and Random Coefficient Variation.” https://www.jstor.org/stable/1911963  
- Ljung, G.M. & Box, G.E.P. (1978). *Biometrika*: “On a Measure of Lack of Fit in Time Series Models.” https://www.jstor.org/stable/2335207  
- Engle, R.F. (1982). *Econometrica*: “Autoregressive Conditional Heteroscedasticity with Estimates of the Variance of U.K. Inflation.” https://www.jstor.org/stable/1912773  
- Ramsey, J.B. (1969). *JRSS B*: “Tests for Specification Errors in Classical Linear Least Squares Regression Analysis.” https://www.jstor.org/stable/2984219  

### Robust regression
- Huber, P.J. (1964). *Annals of Mathematical Statistics*: “Robust Estimation of a Location Parameter.” https://projecteuclid.org/journals/annals-of-mathematical-statistics/volume-35/issue-1/Robust-Estimation-of-a-Location-Parameter/10.1214/aoms/1177703732.full  
- Koenker, R. & Bassett, G. (1978). *Econometrica*: “Regression Quantiles.” https://www.jstor.org/stable/1913643  

### Stability / breaks / regimes
- Chow, G.C. (1960). *Econometrica*: “Tests of Equality Between Sets of Coefficients in Two Linear Regressions.” https://www.jstor.org/stable/1910133  
- Brown, R.L., Durbin, J., & Evans, J.M. (1975). *JRSS B*: “Techniques for Testing the Constancy of Regression Relationships over Time.” https://www.jstor.org/stable/2984889  
- Bai, J. & Perron, P. (2003). *Journal of Applied Econometrics*: “Computation and analysis of multiple structural change models.” https://onlinelibrary.wiley.com/doi/abs/10.1002/jae.659  
- Hamilton, J.D. (1989). *Econometrica*: “A New Approach to the Economic Analysis of Nonstationary Time Series and the Business Cycle.” https://www.jstor.org/stable/1912559  

### Forecast evaluation
- Diebold, F.X. & Mariano, R.S. (1995). *Journal of Business & Economic Statistics*: “Comparing Predictive Accuracy.” https://www.tandfonline.com/doi/abs/10.1080/07350015.1995.10524599  
- Hyndman & Athanasopoulos, *Forecasting: Principles and Practice* — rolling-origin time series cross-validation: https://otexts.com/fpp3/tscv.html  

### Mixed frequency / ragged edge
- Ghysels, E., Santa-Clara, P., & Valkanov, R. (2004). “The MIDAS Touch: Mixed Data Sampling Regression Models.” PDF: https://rady.ucsd.edu/_files/faculty-research/valkanov/midas-touch.pdf  
- Giannone, D., Reichlin, L., & Small, D. (2006/2008-era nowcasting line) — ECB working paper “Nowcasting GDP and inflation”: https://www.ecb.europa.eu/pub/pdf/scpwps/ecbwp633.pdf  

---

## Change log
- 2025-12-23: Initial version created from interview prep notes and expanded with macro-time-series specifics.