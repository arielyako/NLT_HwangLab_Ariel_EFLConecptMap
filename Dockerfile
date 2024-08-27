# syntax=docker/dockerfile:1

FROM python:3.11.2-buster

WORKDIR /LigMAP

COPY . /LigMAP

# Install dependencies for mysqlclient
RUN apt-get update && apt-get install -y \
    python3-dev \
    default-libmysqlclient-dev \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Set environment variables for mysqlclient
ENV MYSQLCLIENT_CFLAGS="-I/usr/include/mysql"
ENV MYSQLCLIENT_LDFLAGS="-L/usr/lib/x86_64-linux-gnu"

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

ENV FLASK_APP=app.py

EXPOSE 5000

# Run app.py when the container launches
CMD ["python", "app.py"]
