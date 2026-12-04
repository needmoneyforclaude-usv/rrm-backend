-- NEED-57: fiecare utilizator alege daca primeste si email,
-- pe langa notificarile din aplicatie. Implicit da.
ALTER TABLE users
    ADD COLUMN IF NOT EXISTS email_notifications BOOLEAN NOT NULL DEFAULT TRUE;
