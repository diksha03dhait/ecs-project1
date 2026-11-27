
# Base Python image
FROM python:3.12-slim

# Working directory inside container
WORKDIR /app

# Copy dependency file
COPY app/requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app/ .

# Application configuration
ENV APP_VERSION=1.0.0
ENV ENVIRONMENT=production

# Expose application port
EXPOSE 5000

# Start application using Gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
