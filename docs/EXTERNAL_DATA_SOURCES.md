# External air-quality data source

## Open-Meteo Air Quality API

- Endpoint: https://air-quality-api.open-meteo.com/v1/air-quality
- Official API documentation: https://open-meteo.com/en/docs/air-quality-api
- Source data: Copernicus Atmosphere Monitoring Service (CAMS) global and European atmospheric-composition forecast products.
- Variables used: PM2.5, PM10, European AQI and US AQI; units and model-grid coordinates are retained from the response.
- The API returns hourly forecast/model values, not readings from a local physical sensor. The model grid may be several kilometres from the requested coordinate; the response records both requested and model-grid locations.
- Open-Meteo documents free access for non-commercial use and a commercial API key for reserved commercial resources. Review current terms before commercial use; retain source attribution.

## Adapter and endpoint

The validated adapter is `App/Services/open_meteo_air_quality.py`. The API route is `/api/air-quality?latitude=13.05&longitude=80.25&forecast_days=1`. Tests use a mocked response; CI does not depend on the live service. Invalid source payloads fail closed and the API reports a source-unavailable error rather than returning synthetic readings.

This integration is a real external forecast-data connector. It does not provide station measurements, historical ground truth, sensor calibration, or evidence that the model is accurate for a particular city or incident.
