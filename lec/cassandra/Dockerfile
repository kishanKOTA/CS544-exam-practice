FROM ubuntu:24.04
RUN apt-get update; apt-get install -y wget curl openjdk-17-jdk python3-pip iproute2

# Python stuff
RUN pip3 install --break-system-packages cassandra-driver==3.30.1 jupyterlab==4.6.5 pandas==3.1.0

# CASSANDRA
RUN wget https://dlcdn.apache.org/cassandra/5.0.9/apache-cassandra-5.0.9-bin.tar.gz && tar -xf apache-cassandra-5.0.9-bin.tar.gz && rm apache-cassandra-5.0.9-bin.tar.gz

ENV JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
ENV PATH="${PATH}:/apache-cassandra-5.0.9/bin"

COPY cassandra.sh /cassandra.sh
CMD ["sh", "/cassandra.sh"]
