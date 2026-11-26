-- LOCAL DEVELOPMENT ONLY: one PostgreSQL server, one database per service.
-- On AWS the same three databases live on the RDS instance (see infra/).
CREATE DATABASE users_db;
CREATE DATABASE bookings_db;
CREATE DATABASE notifications_db;
