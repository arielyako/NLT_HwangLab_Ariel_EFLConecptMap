FROM python:3.11.2

WORKDIR /LigMAP

COPY . /LigMAP

# Install Python dependencies
RUN pip install --upgrade pip
RUN pip install -r requirements.txt

EXPOSE 5000

# Run app.py when the container launches
CMD ["python","app.py"]
