#!/bin/bash

echo "Starting the development server..."

.venv/Scripts/activate

$env:FLASK_APP = "src"

# Set a default port if not provided
$env:PORT = "8080"

flask run --host=0.0.0.0 --port=$env:PORT
