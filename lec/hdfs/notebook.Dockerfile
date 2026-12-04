FROM p4-hdfs
RUN pip3 install jupyterlab==4.6.4 jupyter-client==8.10.0 pyarrow==26.0.0 pandas==3.0.6 requests==2.34.2 nbconvert==7.17.2 --break-system-packages
CMD export CLASSPATH=`$HADOOP_HOME/bin/hdfs classpath --glob` && \
    python3 -m jupyterlab --no-browser --ip=0.0.0.0 --port=5000 --allow-root --NotebookApp.token=''
