
CREATE TYPE AddressType AS (
    street    VARCHAR(120),
    city      VARCHAR(60),
    zip_code  VARCHAR(10)
);


CREATE TYPE EngineType AS (
    fuel        VARCHAR(20),   
    capacity_cc INT,         
    horsepower  INT
);


CREATE TYPE OwnerHistoryType AS (
    previous_owners      INT,
    ownership_periods    TEXT[],  
    accident_history     BOOLEAN
);


ALTER TABLE customer
    ADD COLUMN address_typed AddressType;

UPDATE customer
   SET address_typed = ROW(NULL, address, NULL)::AddressType
 WHERE address IS NOT NULL;

ALTER TABLE supplier
    ADD COLUMN address_typed AddressType;

UPDATE supplier
   SET address_typed = ROW(NULL, address, NULL)::AddressType
 WHERE address IS NOT NULL;


ALTER TABLE vehicle
    ADD COLUMN engine         EngineType,
    ADD COLUMN owner_history  OwnerHistoryType;




CREATE OR REPLACE FUNCTION format_address(a AddressType) RETURNS TEXT AS $$
BEGIN
    RETURN COALESCE(a.street || ', ', '')
        || COALESCE(a.city, '')
        || CASE WHEN a.zip_code IS NOT NULL THEN ' ' || a.zip_code ELSE '' END;
END;
$$ LANGUAGE plpgsql IMMUTABLE;


CREATE OR REPLACE FUNCTION is_economical_engine(e EngineType) RETURNS BOOLEAN AS $$
BEGIN
    RETURN e.capacity_cc IS NOT NULL AND e.capacity_cc <= 1400;
END;
$$ LANGUAGE plpgsql IMMUTABLE;
 risky)
CREATE OR REPLACE FUNCTION used_car_risk(o OwnerHistoryType) RETURNS INT AS $$
DECLARE risk INT := 0;
BEGIN
    IF o.previous_owners IS NULL THEN RETURN NULL; END IF;
    risk := o.previous_owners * 10;
    IF o.accident_history THEN risk := risk + 30; END IF;
    IF o.ownership_periods IS NOT NULL
       AND array_length(o.ownership_periods, 1) < o.previous_owners THEN
        risk := risk + 5;   -- ownership gaps
    END IF;
    RETURN risk;
END;
$$ LANGUAGE plpgsql IMMUTABLE;


CREATE TABLE vehicle_new (
    warranty_months    SMALLINT NOT NULL DEFAULT 12 CHECK (warranty_months > 0),
    first_registration DATE     NOT NULL DEFAULT CURRENT_DATE,
    CONSTRAINT chk_new_is_new CHECK (condition = 'new')
) INHERITS (vehicle);

CREATE TABLE vehicle_used (
    previous_owner_count SMALLINT NOT NULL DEFAULT 0 CHECK (previous_owner_count >= 0),
    CONSTRAINT chk_used_is_used CHECK (condition = 'used')
) INHERITS (vehicle);


INSERT INTO vehicle_new
       (brand, model, year, price, color, mileage, condition, status, supplier_id,
        engine, warranty_months)
VALUES ('Renault',  'Clio',    2025, 2200000.00, 'Blue',   0, 'new', 'available', 1,
        ROW('petrol', 999, 90)::EngineType,  36),
       ('Peugeot',  '2008',    2025, 3400000.00, 'Orange', 0, 'new', 'available', 1,
        ROW('petrol', 1199, 130)::EngineType, 24);

INSERT INTO vehicle_used
       (brand, model, year, price, color, mileage, condition, status, supplier_id,
        engine, owner_history, previous_owner_count)
VALUES ('Toyota',   'Yaris',   2018,  950000.00, 'White',  90000, 'used', 'available', 2,
        ROW('petrol', 1329, 99)::EngineType,
        ROW(2, ARRAY['2018-2020','2020-2023'], FALSE)::OwnerHistoryType, 2),
       ('Volkswagen','Golf',   2017, 1250000.00, 'Black', 120000, 'used', 'available', 2,
        ROW('diesel', 1598, 110)::EngineType,
        ROW(3, ARRAY['2017-2018','2018-2021'], TRUE)::OwnerHistoryType, 3);


SELECT vehicle_id, brand, model, condition, price FROM vehicle ORDER BY vehicle_id;


SELECT brand, model, warranty_months FROM vehicle_new;

SELECT brand, model, previous_owner_count,
       (owner_history).accident_history
  FROM vehicle_used;

SELECT brand, model,
       (engine).fuel, (engine).horsepower,
       is_economical_engine(engine) AS economical
  FROM vehicle
 WHERE engine IS NOT NULL;

SELECT first_name, last_name, format_address(address_typed) AS full_address
  FROM customer
 WHERE address_typed IS NOT NULL;

s
SELECT brand, model, price,
       used_car_risk(owner_history) AS risk_score
  FROM vehicle_used
 ORDER BY risk_score DESC;
