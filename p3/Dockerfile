FROM ubuntu:24.04

WORKDIR /app

RUN apt-get update && \
    apt-get install -y software-properties-common && \
    add-apt-repository -y ppa:deadsnakes/ppa && \
    apt-get update && \
    apt-get install -y python3.14-nogil python3.14-dev libffi-dev curl && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

# Install pip for python3.14-nogil
RUN curl https://bootstrap.pypa.io/get-pip.py -o get-pip.py && python3.14-nogil get-pip.py
# requirements.txt pins versions that ship free-threaded (cp314t) wheels, so
# nothing compiles from source and nothing re-enables the GIL on import.
COPY requirements.txt ./
RUN python3.14-nogil -m pip install -r requirements.txt

COPY analyze.py bench.py starter.py ./

# input is mounted at /data (read-only); output files are written to /out
WORKDIR /out
