#!/bin/bash
# Database restore script

set -e

# Check arguments
if [ $# -lt 1 ]; then
    echo "Usage: $0 <backup_file>"
    exit 1
fi

BACKUP_FILE="$1"
DB_NAME="${DB_NAME:-remote_desktop}"
DB_USER="${DB_USER:-postgres}"
DB_HOST="${DB_HOST:-localhost}"

# Check if backup file exists
if [ ! -f "$BACKUP_FILE" ]; then
    echo "Error: Backup file not found: $BACKUP_FILE"
    exit 1
fi

# Decompress if needed
if [[ "$BACKUP_FILE" == *.gz ]]; then
    echo "Decompressing backup..."
    gunzip -c "$BACKUP_FILE" > /tmp/restore.dump
    BACKUP_FILE="/tmp/restore.dump"
fi

# Confirm restore
read -p "This will restore database '$DB_NAME'. Continue? (yes/no): " confirm
if [ "$confirm" != "yes" ]; then
    echo "Restore cancelled"
    exit 0
fi

# Drop existing database
echo "Dropping existing database..."
dropdb -h "$DB_HOST" -U "$DB_USER" --if-exists "$DB_NAME"

# Create new database
echo "Creating new database..."
createdb -h "$DB_HOST" -U "$DB_USER" "$DB_NAME"

# Restore backup
echo "Restoring backup..."
pg_restore -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" "$BACKUP_FILE"

# Clean up
if [ -f "/tmp/restore.dump" ]; then
    rm /tmp/restore.dump
fi

echo "Restore completed successfully"
