# Use python 3.10 slim base image
FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy app source code
COPY main.py .
COPY templates ./templates

# Expose port 8000
EXPOSE 8000

# Run uvicorn server on container start
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

