FROM ubuntu:26.04
RUN apt-get update && apt-get install -y wget curl openjdk-17-jdk-headless python3-pip iproute2 nano

RUN wget -q https://dlcdn.apache.org/hadoop/common/hadoop-3.5.0/hadoop-3.5.0.tar.gz && \
    tar -xf hadoop-3.5.0.tar.gz && \
    rm hadoop-3.5.0.tar.gz

ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
ENV PATH="${PATH}:/hadoop-3.5.0/bin"
ENV HADOOP_HOME=/hadoop-3.5.0
