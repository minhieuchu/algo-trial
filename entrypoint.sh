#!/bin/bash

# Read secrets from files and export as environment variables
if [ -f "$MAIL_USERNAME_FILE" ]; then
  export MAIL_USERNAME=$(cat "$MAIL_USERNAME_FILE")
fi
if [ -f "$MAIL_FROM_FILE" ]; then
  export MAIL_FROM=$(cat "$MAIL_FROM_FILE")
fi
if [ -f "$POSTGRES_PASSWORD_FILE" ]; then
  export POSTGRES_PASSWORD=$(cat "$POSTGRES_PASSWORD_FILE")
fi

# Start the application
python app/main.py
