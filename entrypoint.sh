#!/bin/bash
set -e

echo "🚀 Starting Fitness Coaching API..."

# Wait for database to be ready
echo "⏳ Waiting for database to be ready..."
until pg_isready -h db -U postgres; do
  echo "Database is unavailable - sleeping"
  sleep 2
done

echo "✅ Database is ready!"

# Run database migrations
echo "🔄 Running database migrations..."
alembic upgrade head

echo "✅ Migrations complete!"

# Start the application
echo "🎯 Starting application..."
exec "$@"

