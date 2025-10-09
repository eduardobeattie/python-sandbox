FROM python:3.13-alpine

WORKDIR /app

COPY requirements.txt .

COPY app.py .

RUN pip install -r requirements.txt

RUN rm requirements.txt

CMD ["python", "app.py"]