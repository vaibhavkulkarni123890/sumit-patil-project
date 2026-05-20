#!/bin/bash
set -e

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" <<-EOSQL
    CREATE DATABASE auth_db;
    CREATE DATABASE orders_db;
    GRANT ALL PRIVILEGES ON DATABASE auth_db TO shopsphere;
    GRANT ALL PRIVILEGES ON DATABASE orders_db TO shopsphere;
EOSQL
