# syntax=docker/dockerfile:1

FROM python:3.11-slim-buster

WORKDIR /main

COPY ./requirements.txt requirements.txt
RUN pip3 install -r requirements.txt

ENV FLASK_APP=app.py


COPY . .
EXPOSE 5000
CMD [ "python3", "-m" , "-u" , "flask", "run", "--host=0.0.0.0"]