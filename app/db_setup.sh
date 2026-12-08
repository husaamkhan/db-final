#!/bin/bash

set -e

# ========================================================================
# CONFIGURATION
# ========================================================================

DB_NAME="system_db"
DB_USER="app_user"
DB_PASSWORD="password"

DDL_FILE="../sql/DDL.sql"
DML_FILE="../sql/DML.sql"

for f in "$DDL_FILE" "$DML_FILE"; do
    if [[ ! -f "$f" ]]; then
        echo "Missing file: $f"
        exit 1
    fi
done


# ========================================================================
# CREATE DATABASE USER
# ========================================================================

echo "Setting up PostgreSQL user..."

sudo -u postgres psql -v ON_ERROR_STOP=1 \
    -v db_user="$DB_USER" \
    -v db_password="$DB_PASSWORD" <<'SQL'

SELECT format(
    'CREATE ROLE %I LOGIN PASSWORD %L',
    :'db_user',
    :'db_password'
)
WHERE NOT EXISTS (
    SELECT FROM pg_roles WHERE rolname = :'db_user'
)
\gexec

ALTER ROLE :"db_user" WITH LOGIN PASSWORD :'db_password';

SQL


# ========================================================================
# CREATE DATABASE
# ========================================================================

if sudo -u postgres psql -tAc \
    "SELECT 1 FROM pg_database WHERE datname = '$DB_NAME'" | grep -q 1; then

    read -r -p "Database '$DB_NAME' already exists. Recreate it? [y/N] " answer

    if [[ "$answer" != "y" && "$answer" != "Y" ]]; then
        echo "Setup cancelled."
        exit 0
    fi

    sudo -u postgres dropdb "$DB_NAME"
fi

sudo -u postgres createdb -O "$DB_USER" "$DB_NAME"


# ========================================================================
# SCHEMA (ddl.sql)
# ========================================================================
# The file is fed through stdin so the postgres OS user does not need
# read access to the project directory.

echo "Creating database schema..."

sudo -u postgres psql -v ON_ERROR_STOP=1 -d "$DB_NAME" < "$DDL_FILE"


# ========================================================================
# SEED DATA (dml.sql)
# ========================================================================

echo "Inserting seed data..."

sudo -u postgres psql -v ON_ERROR_STOP=1 -d "$DB_NAME" < "$DML_FILE"


echo ""
echo "Database setup completed successfully."
echo "Database: $DB_NAME"
echo "PostgreSQL user: $DB_USER"
