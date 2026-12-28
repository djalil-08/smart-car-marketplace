
CREATE TYPE vehicle_condition AS ENUM ('new', 'used');
CREATE TYPE vehicle_status    AS ENUM ('available', 'reserved', 'sold');
CREATE TYPE payment_method    AS ENUM ('cash', 'card', 'bank_transfer', 'financing');
CREATE TYPE employee_position AS ENUM ('admin', 'sales', 'manager');


CREATE TABLE customer (
    customer_id   SERIAL       PRIMARY KEY,
    first_name    VARCHAR(50)  NOT NULL,
    last_name     VARCHAR(50)  NOT NULL,
    phone         VARCHAR(20),
    email         VARCHAR(120) UNIQUE,
    address       TEXT,
    created_at    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);


CREATE TABLE employee (
    employee_id   SERIAL            PRIMARY KEY,
    name          VARCHAR(100)      NOT NULL,
    position      employee_position NOT NULL DEFAULT 'sales',
    phone         VARCHAR(20),
    email         VARCHAR(120)      UNIQUE,
    password_hash VARCHAR(255)      NOT NULL
);

CREATE TABLE supplier (
    supplier_id SERIAL       PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    phone       VARCHAR(20),
    address     TEXT
);

CREATE TABLE vehicle (
    vehicle_id  SERIAL            PRIMARY KEY,
    brand       VARCHAR(50)       NOT NULL,
    model       VARCHAR(50)       NOT NULL,
    year        SMALLINT          NOT NULL
                CHECK (year BETWEEN 1950 AND EXTRACT(YEAR FROM CURRENT_DATE)::int + 1),
    price       NUMERIC(12,2)     NOT NULL CHECK (price > 0),
    color       VARCHAR(30),
    mileage     INTEGER           NOT NULL DEFAULT 0 CHECK (mileage >= 0),
    condition   vehicle_condition NOT NULL,
    status      vehicle_status    NOT NULL DEFAULT 'available',
    supplier_id INTEGER           REFERENCES supplier (supplier_id) ON DELETE SET NULL,
    created_at  TIMESTAMP         NOT NULL DEFAULT CURRENT_TIMESTAMP,
    sold_at     TIMESTAMP,
  
    CONSTRAINT chk_new_car_no_mileage
        CHECK (condition <> 'new' OR mileage = 0)
);


CREATE TABLE purchase (
    purchase_id   SERIAL        PRIMARY KEY,
    purchase_date TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    amount        NUMERIC(12,2) NOT NULL CHECK (amount > 0),
    supplier_id   INTEGER       NOT NULL REFERENCES supplier (supplier_id),
    vehicle_id    INTEGER       NOT NULL UNIQUE REFERENCES vehicle (vehicle_id),
    CONSTRAINT uq_purchase_vehicle UNIQUE (vehicle_id)  -- a vehicle is bought once
);

CREATE TABLE sale (
    sale_id     SERIAL        PRIMARY KEY,
    sale_date   TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    amount      NUMERIC(12,2) NOT NULL CHECK (amount >= 0),
    customer_id INTEGER       NOT NULL REFERENCES customer (customer_id),
    vehicle_id  INTEGER       NOT NULL UNIQUE REFERENCES vehicle (vehicle_id),
    employee_id INTEGER       NOT NULL REFERENCES employee (employee_id),
    CONSTRAINT uq_sale_vehicle UNIQUE (vehicle_id)      -- a vehicle is sold once
);

CREATE TABLE payment (
    payment_id SERIAL        PRIMARY KEY,
    sale_id    INTEGER       NOT NULL REFERENCES sale (sale_id) ON DELETE CASCADE,
    method     payment_method NOT NULL,
    amount     NUMERIC(12,2) NOT NULL CHECK (amount > 0),
    paid_at    TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_vehicle_brand_model ON vehicle (brand, model);
CREATE INDEX idx_vehicle_condition  ON vehicle (condition);
CREATE INDEX idx_vehicle_status     ON vehicle (status);
CREATE INDEX idx_customer_name      ON customer (last_name, first_name);
CREATE INDEX idx_sale_date          ON sale (sale_date);
CREATE INDEX idx_purchase_date      ON purchase (purchase_date);


CREATE OR REPLACE FUNCTION mark_vehicle_sold() RETURNS trigger AS $$
BEGIN
    UPDATE vehicle
       SET status  = 'sold',
           sold_at = NEW.sale_date
     WHERE vehicle_id = NEW.vehicle_id
       AND status <> 'sold';
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_sale_marks_sold
AFTER INSERT ON sale
FOR EACH ROW EXECUTE FUNCTION mark_vehicle_sold();



CREATE VIEW v_monthly_sales AS
SELECT DATE_TRUNC('month', s.sale_date)        AS month,
       COUNT(*)                                AS vehicles_sold,
       SUM(s.amount)                           AS total_revenue,
       AVG(s.amount)                           AS avg_sale_amount
  FROM sale s
 GROUP BY DATE_TRUNC('month', s.sale_date)
 ORDER BY month;

CREATE VIEW v_most_sold_brands AS
SELECT v.brand,
       COUNT(*)        AS units_sold,
       SUM(s.amount)   AS revenue
  FROM sale s
  JOIN vehicle v ON v.vehicle_id = s.vehicle_id
 GROUP BY v.brand
 ORDER BY units_sold DESC;

CREATE VIEW v_inventory AS
SELECT brand,
       condition,
       status,
       COUNT(*)                            AS units,
       MIN(price)                          AS min_price,
       MAX(price)                          AS max_price,
       AVG(price)::numeric(12,2)           AS avg_price
  FROM vehicle
 GROUP BY brand, condition, status
 ORDER BY brand;

INSERT INTO supplier (name, phone, address) VALUES
    ('AutoImport DZ', '0555-111-222', 'Algiers Port Zone'),
    ('Premium Motors', '0666-333-444', 'Oran Business District');

INSERT INTO employee (name, position, phone, email, password_hash) VALUES
    ('Sara Admin',  'admin', '0770-000-001', 'sara@scms.dz',  'hash_admin_placeholder'),
    ('Karim Sales', 'sales', '0770-000-002', 'karim@scms.dz', 'hash_sales_placeholder');

INSERT INTO customer (first_name, last_name, phone, email, address) VALUES
    ('Amine', 'Benali',   '0551-100-200', 'amine.b@mail.dz',  'Hydra, Algiers'),
    ('Lina',  'Haddad',   '0662-300-400', 'lina.h@mail.dz',   'Bab Ezzouar, Algiers'),
    ('Yacine','Merah',    '0773-500-600', NULL,               'Oran');

INSERT INTO vehicle (brand, model, year, price, color, mileage, condition, status, supplier_id) VALUES
    ('Renault',  'Symbol',   2024, 1850000.00, 'White',  0,      'new',  'available', 1),
    ('Peugeot',  '208',      2023, 2600000.00, 'Grey',   0,      'new',  'available', 1),
    ('Toyota',   'Corolla',  2019, 1450000.00, 'Silver', 68000,  'used', 'available', 2),
    ('Hyundai',  'Tucson',   2021, 3100000.00, 'Black',  42000,  'used', 'available', 2);


INSERT INTO purchase (amount, supplier_id, vehicle_id)
VALUES (1700000.00, 1, 1), (2800000.00, 1, 2), (1150000.00, 2, 3), (2600000.00, 2, 4);

INSERT INTO sale (amount, customer_id, vehicle_id, employee_id)
VALUES (1850000.00, 1, 1, 2);

INSERT INTO payment (sale_id, method, amount)
VALUES (1, 'bank_transfer', 1850000.00);
