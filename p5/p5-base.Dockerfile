FROM ubuntu:26.04

# Install required packages
RUN apt-get update && apt-get install -y \
    wget \
    curl \
    openjdk-17-jdk \
    python3-pip \
    net-tools \
    lsof \
    nano \
    sudo


# Install Python dependencies
RUN pip3 install jupyterlab==4.6.4 pandas==3.0.6 pyspark==4.2.1 matplotlib==3.11.2 google-genai==2.33.0 --break-system-packages

# Download and extract Hadoop
RUN wget https://dlcdn.apache.org/hadoop/common/hadoop-3.5.0/hadoop-3.5.0.tar.gz && \
    tar -xf hadoop-3.5.0.tar.gz && \
    rm hadoop-3.5.0.tar.gz

# Download and extract Spark
RUN wget https://dlcdn.apache.org/spark/spark-4.2.1/spark-4.2.1-bin-hadoop3.tgz && \
    tar -xf spark-4.2.1-bin-hadoop3.tgz && \
    rm spark-4.2.1-bin-hadoop3.tgz


# Set environment variables
ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
ENV PATH="${PATH}:/hadoop-3.5.0/bin"
ENV HADOOP_HOME=/hadoop-3.5.0
