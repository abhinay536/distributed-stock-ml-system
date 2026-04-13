# PySpark ML stack requires NumPy inside the container (host installs do not apply).
FROM apache/spark:3.4.1

USER root
RUN pip install --no-cache-dir "numpy<2"

WORKDIR /opt/spark/work-dir
