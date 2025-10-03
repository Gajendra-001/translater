#!/bin/bash

echo "Starting Nepali & Sinhalese Translation System..."

if ! command -v docker &> /dev/null; then
    echo "Docker is not installed. Please install Docker first."
    exit 1
fi

# Determine compose command (supports v1 'docker-compose' and v2 'docker compose')
if command -v docker-compose &> /dev/null; then
    COMPOSE_CMD="docker-compose"
elif docker compose version &> /dev/null; then
    COMPOSE_CMD="docker compose"
else
    echo "Docker Compose is not installed. Install docker-compose (v1) or Docker Compose v2 (docker compose)."
    exit 1
fi

echo "Using Compose command: $COMPOSE_CMD"

echo "Building Docker image..."
$COMPOSE_CMD build

echo "Starting containers..."
$COMPOSE_CMD up -d

echo "Waiting for application to start..."
sleep 5

echo "Running database migrations..."
$COMPOSE_CMD exec -T web python manage.py migrate

read -p "Would you like to create a superuser? (y/n) " response
if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
    $COMPOSE_CMD exec web python manage.py createsuperuser
fi

echo ""
echo "=========================================="
echo "Application is running!"
echo "Access the application at: http://localhost:8001"
echo "Admin panel at: http://localhost:8001/admin"
if [ -f "db.sqlite3" ]; then echo "Database file: $(pwd)/db.sqlite3"; fi
if [ -d "media" ]; then echo "Media directory: $(pwd)/media"; fi
echo "=========================================="
echo ""
echo "To stop the application, run: $COMPOSE_CMD down"
echo "To view logs, run: $COMPOSE_CMD logs -f"
