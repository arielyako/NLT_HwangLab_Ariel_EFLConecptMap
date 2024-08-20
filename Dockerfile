# syntax=docker/dockerfile:1

FROM python:3.11-slim-buster

WORKDIR /LigMAP

ADD . /LigMAP

RUN pip install --no-cache-dir -r requirements.txt

ENV FLASK_APP=app.py

EXPOSE 5000

# Run app.py when the container launches
CMD ["python", "app.py"]