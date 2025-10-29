#!/bin/bash
# Database backup script

set -e

# Configuration
BACKUP_DIR="${BACKUP_DIR:-/backups}"
RETENTION_DAYS="${RETENTION_DAYS:-30}"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
DB_NAME="${DB_NAME:-remote_desktop}"
DB_USER="${DB_USER:-postgres}"
DB_HOST="${DB_HOST:-localhost}"

# Create backup directory
mkdir -p "$BACKUP_DIR"

# Backup PostgreSQL
echo "Starting PostgreSQL backup..."
pg_dump -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" -F c -f "$BACKUP_DIR/db_${TIMESTAMP}.dump"

# Compress backup
echo "Compressing backup..."
gzip "$BACKUP_DIR/db_${TIMESTAMP}.dump"

# Upload to S3 (optional)
if [ -n "$S3_BUCKET" ]; then
    echo "Uploading to S3..."
    aws s3 cp "$BACKUP_DIR/db_${TIMESTAMP}.dump.gz" "s3://$S3_BUCKET/backups/"
fi

# Clean old backups
echo "Cleaning old backups..."
find "$BACKUP_DIR" -name "db_*.dump.gz" -mtime +$RETENTION_DAYS -delete

echo "Backup completed successfully: db_${TIMESTAMP}.dump.gz"
