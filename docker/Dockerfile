FROM python:3.12-slim-trixie
RUN apt-get update && apt-get install -y --no-install-recommends openjdk-21-jre-headless bash procps && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir pyspark==4.0.1 pandas==2.2.3 psutil==7.2.2
ENV SPARK_HOME=/usr/local/lib/python3.12/site-packages/pyspark PYSPARK_PYTHON=/usr/local/bin/python SPARK_NO_DAEMONIZE=1
ENV PATH="/usr/local/lib/python3.12/site-packages/pyspark/bin:${PATH}"
WORKDIR /proyecto
