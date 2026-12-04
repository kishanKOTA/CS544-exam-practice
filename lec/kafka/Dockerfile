FROM ubuntu:24.04

# apt
RUN apt-get update; apt-get install -y wget curl openjdk-17-jdk python3-pip iproute2
ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64

# Python
RUN pip3 install --break-system-packages jupyterlab==4.5.6 pandas==3.0.2 matplotlib==3.10.8 kafka-python==2.3.1 grpcio==1.80.0 grpcio-tools==1.80.0

# Kafka (see https://kafka.apache.org/quickstart, KRaft config)
# faster mirror (switch to archive.apache.org if this stops working)
RUN wget https://downloads.apache.org/kafka/4.4.0/kafka_2.13-4.4.0.tgz && \
#RUN wget https://archive.apache.org/dist/kafka/4.4.0/kafka_2.13-4.4.0.tgz && \
    tar -xf kafka_2.13-4.4.0.tgz && \
    rm kafka_2.13-4.4.0.tgz

# from bin/kafka-storage.sh random-uuid
ENV KAFKA_CLUSTER_ID=dCHffFWYTCKWXiesmJMN9w

CMD sh -c "cd /kafka_2.13-4.4.0 && \
    bin/kafka-storage.sh format --standalone -t $KAFKA_CLUSTER_ID -c config/server.properties && \
    bin/kafka-server-start.sh config/server.properties --override auto.create.topics.enable=false"
