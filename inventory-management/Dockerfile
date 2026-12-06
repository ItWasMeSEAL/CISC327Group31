# Use an official Python base image.
FROM python:3.12-slim

# Set the working directory inside the container.
WORKDIR /app

# Prevent unnecessary Python bytecode files.
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install the required dependencies.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application files.
COPY app/ ./app/
COPY run.py .
COPY notification_service.py .

# Expose port 5000.
EXPOSE 5000

# Start the Flask application.
CMD ["python", "-m", "flask", "--app", "run:app", "run", "--host=0.0.0.0", "--port=5000"]
