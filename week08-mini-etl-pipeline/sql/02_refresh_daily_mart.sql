WITH daily_agg AS (
    SELECT
        city,
        DATE(forecast_time AT TIME ZONE 'Asia/Ho_Chi_Minh') AS forecast_date,
        COUNT(*) AS hours_recorded,
        MIN(temperature_c) AS min_temp_c,
        MAX(temperature_c) AS max_temp_c,
        ROUND(AVG(temperature_c), 1) AS avg_temp_c,
        ROUND(AVG(humidity_pct), 0)::INT AS avg_humidity_pct
    FROM fact_weather_hourly
    GROUP BY city, DATE(forecast_time AT TIME ZONE 'Asia/Ho_Chi_Minh')
),
daily_with_lag AS (
    SELECT
        city,
        forecast_date,
        hours_recorded,
        min_temp_c,
        max_temp_c,
        avg_temp_c,
        avg_humidity_pct,
        ROUND(
            avg_temp_c - LAG(avg_temp_c) OVER (PARTITION BY city ORDER BY forecast_date ASC),
            1
        ) AS temp_diff_prev_day_c,
        CASE
            WHEN avg_temp_c >= 33.0 THEN 'Nóng bức'
            WHEN avg_temp_c >= 27.0 THEN 'Ấm áp'
            WHEN avg_temp_c >= 20.0 THEN 'Mát mẻ'
            ELSE 'Se lạnh'
        END AS weather_label
    FROM daily_agg
)
INSERT INTO mart_weather_daily (
    city,
    forecast_date,
    hours_recorded,
    min_temp_c,
    max_temp_c,
    avg_temp_c,
    avg_humidity_pct,
    temp_diff_prev_day_c,
    weather_label,
    refreshed_at
)
SELECT
    city,
    forecast_date,
    hours_recorded,
    min_temp_c,
    max_temp_c,
    avg_temp_c,
    avg_humidity_pct,
    temp_diff_prev_day_c,
    weather_label,
    CURRENT_TIMESTAMP
FROM daily_with_lag
ON CONFLICT (city, forecast_date) DO UPDATE SET
    hours_recorded = EXCLUDED.hours_recorded,
    min_temp_c = EXCLUDED.min_temp_c,
    max_temp_c = EXCLUDED.max_temp_c,
    avg_temp_c = EXCLUDED.avg_temp_c,
    avg_humidity_pct = EXCLUDED.avg_humidity_pct,
    temp_diff_prev_day_c = EXCLUDED.temp_diff_prev_day_c,
    weather_label = EXCLUDED.weather_label,
    refreshed_at = CURRENT_TIMESTAMP;
