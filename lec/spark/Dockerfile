FROM ubuntu:26.04
RUN apt-get update && apt-get install -y wget curl openjdk-17-jdk-headless python3-pip iproute2 nano unzip

# SPARK
RUN wget https://dlcdn.apache.org/spark/spark-4.2.1/spark-4.2.1-bin-hadoop3.tgz && \
    tar -xf spark-4.2.1-bin-hadoop3.tgz && \
    rm spark-4.2.1-bin-hadoop3.tgz

# HDFS
RUN wget -q https://dlcdn.apache.org/hadoop/common/hadoop-3.5.0/hadoop-3.5.0.tar.gz && \
    tar -xf hadoop-3.5.0.tar.gz && \
    rm hadoop-3.5.0.tar.gz

# Jupyter
RUN pip3 install --no-cache-dir jupyterlab==4.6.4 pandas==3.0.6 pyarrow==26.0.0 pyspark==4.2.1 matplotlib==3.11.2 --break-system-packages

ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
ENV PATH="${PATH}:/hadoop-3.5.0/bin"
ENV HADOOP_HOME=/hadoop-3.5.0
