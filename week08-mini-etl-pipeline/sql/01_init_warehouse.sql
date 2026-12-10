CREATE TABLE IF NOT EXISTS fact_weather_hourly (
    city VARCHAR(80) NOT NULL,
    forecast_time TIMESTAMPTZ NOT NULL,
    temperature_c NUMERIC(4, 1) NOT NULL CHECK (temperature_c BETWEEN -10.0 AND 55.0),
    humidity_pct INT NOT NULL CHECK (humidity_pct BETWEEN 0 AND 100),
    wind_speed_kmh NUMERIC(5, 1) NOT NULL CHECK (wind_speed_kmh >= 0),
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (city, forecast_time)
);

CREATE TABLE IF NOT EXISTS mart_weather_daily (
    city VARCHAR(80) NOT NULL,
    forecast_date DATE NOT NULL,
    hours_recorded INT NOT NULL,
    min_temp_c NUMERIC(4, 1) NOT NULL,
    max_temp_c NUMERIC(4, 1) NOT NULL,
    avg_temp_c NUMERIC(4, 1) NOT NULL,
    avg_humidity_pct INT NOT NULL,
    temp_diff_prev_day_c NUMERIC(4, 1),
    weather_label VARCHAR(30) NOT NULL,
    refreshed_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (city, forecast_date)
);
