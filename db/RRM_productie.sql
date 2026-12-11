-- NEED-88: baza de date pentru instalarea la beneficiar.
-- Contine doar tabelele si categoriile de baza, fara date de test.
-- Dupa rulare: pornirea serverului aplica migrarile, apoi
-- python db\creeaza_admin.py creeaza primul administrator.

CREATE TABLE teams (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL
);

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    name VARCHAR(100) NOT NULL,
    role VARCHAR(20) NOT NULL,
    affiliation_date DATE NOT NULL,
    team_id INT REFERENCES teams(id)
);

CREATE TABLE categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL
);

CREATE TABLE resources (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    price_per_hour DECIMAL(10,2) NOT NULL,
    category_id INT REFERENCES categories(id)
);

CREATE TABLE maintenance (
    id SERIAL PRIMARY KEY,
    resource_id INT REFERENCES resources(id),
    start_time TIMESTAMP NOT NULL,
    end_time TIMESTAMP NOT NULL,
    reason VARCHAR(255)
);

CREATE TABLE reservations (
    id SERIAL PRIMARY KEY,
    resource_id INT REFERENCES resources(id),
    team_id INT REFERENCES teams(id),
    user_id INT REFERENCES users(id),
    start_time TIMESTAMP NOT NULL,
    end_time TIMESTAMP NOT NULL,
    price DECIMAL(10,2),
    discount DECIMAL(5,2) DEFAULT 0,
    final_price DECIMAL(10,2),
    status VARCHAR(20) DEFAULT 'PENDING'
);

CREATE TABLE notifications (
    id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(id),
    message VARCHAR(255) NOT NULL,
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);

INSERT INTO categories (name) VALUES
    ('Roboti'), ('Calcul'), ('Sali'), ('Laboratoare');

-- 001 si 003 adauga/modifica doar date de test, deci nu se aplica aici.
CREATE TABLE IF NOT EXISTS schema_migrations (
    name VARCHAR(255) PRIMARY KEY,
    applied_at TIMESTAMP NOT NULL DEFAULT NOW()
);
INSERT INTO schema_migrations (name) VALUES
    ('001_resources_test_data.sql'),
    ('003_hash_test_passwords.sql');
