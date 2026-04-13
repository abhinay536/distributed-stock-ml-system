FROM apache/spark:3.4.1

USER root
COPY api/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

WORKDIR /opt/spark/work-dir
