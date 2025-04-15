# Use a lightweight base image
FROM python:3.11.2

# Set the working directory in the container
WORKDIR /app

# Copy only the requirements file first to leverage Docker cache
COPY requirements.txt .

# Install dependencies, including build essentials for mysqlclient
RUN apt-get update && \
    pip install --no-cache-dir -r requirements.txt && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# Copy the application code
COPY . .

# Expose the port the app runs on
EXPOSE 5000

# Set the entrypoint for the container
CMD ["python", "app.py"]
