# Evaluation protocol

## External air-quality source
The Open-Meteo adapter retrieves hourly PM2.5, PM10, European AQI and US AQI values from the Open-Meteo Air Quality API. The adapter preserves the requested coordinates separately from the model-grid coordinates and labels the response as forecast/model data rather than station measurements. Parser tests use a fixed fixture; live network tests are not required for CI.

## Synthetic sensor simulator
The traffic, AQI, waste and noise sensor generators are synthetic. They now accept an explicit random seed and timestamp so the same input parameters produce byte-for-byte comparable sensor records. The hotspot and bin-overflow stubs also accept explicit seeds. Default calls remain stochastic and use the current timestamp.

## Required evaluation
- Keep synthetic sensor outputs clearly labelled and separate from Open-Meteo forecasts.
- Record source, model-grid coordinates, timezone, units and retrieval timestamp for external data.
- Evaluate forecast error against independent station measurements before describing predictions as measured air quality.
- Report data freshness, missingness, spatial coverage and temporal alignment.
- Do not describe random hotspot or overflow stubs as predictive models.

## Limitations
The external air-quality adapter retrieves CAMS model forecast data, not local station observations. The traffic, waste, noise and hotspot outputs remain synthetic placeholders. No calibrated traffic prediction, waste sensor integration or operational city deployment is claimed.
