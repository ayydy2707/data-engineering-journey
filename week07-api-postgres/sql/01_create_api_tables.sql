DROP TABLE IF EXISTS api_products_catalog;

CREATE TABLE api_products_catalog (
    external_product_id INT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    category VARCHAR(100) NOT NULL,
    brand VARCHAR(100) NOT NULL,
    price NUMERIC(10, 2) NOT NULL CHECK (price >= 0),
    rating NUMERIC(3, 2),
    stock INT NOT NULL DEFAULT 0,
    tags JSONB,
    source_updated_at TIMESTAMPTZ,
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
