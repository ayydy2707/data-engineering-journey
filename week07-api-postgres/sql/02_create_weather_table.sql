DROP TABLE IF EXISTS hcm_weather_hourly;

CREATE TABLE hcm_weather_hourly (
    forecast_time TIMESTAMPTZ PRIMARY KEY,
    temperature_c NUMERIC(4, 1) NOT NULL,
    humidity_pct INT NOT NULL CHECK (humidity_pct BETWEEN 0 AND 100),
    fetched_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
