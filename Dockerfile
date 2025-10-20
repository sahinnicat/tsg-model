FROM harbor.kocfinans.com.tr/devops/python3.9-ml-base:0.1.4
RUN apt-get update && apt-get install -y tesseract-ocr-tur


COPY ./src /app/src
COPY ./tasks /app/tasks
COPY ./requirements.txt /app


WORKDIR /app

ENV PYTHONPATH="/app"

RUN pip install --index-url https://nexus.kocfinans.com.tr/repository/pypi/simple/  \
    --trusted-host nexus.kocfinans.com.tr --no-cache-dir -r requirements.txt