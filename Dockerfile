# Base image - Python 3.10 slim version for a lighter build
FROM python:3.10-slim

# Set working directory inside the container
WORKDIR /app

# Copy requirements file first to leverage Docker cache
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the project files
COPY . .

# Expose the port your app runs on (Assuming 8000 for standard webhooks/APIs)
EXPOSE 8000

# Command to run the application
# Agar Flask/FastAPI hai toh command thori different ho sakti hai (e.g., uvicorn ya gunicorn)
CMD ["python", "main.py"]