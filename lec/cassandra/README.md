# Build and Deploy

```
docker build . -t cassandra-demo
docker compose up -d
```

# Starting Jupyterlab

```
docker exec -d <CONTAINER> python3 -m jupyterlab --no-browser --ip=0.0.0.0 --port=5000 --allow-root --NotebookApp.token=''
```

# Connect to Cassandra

```
from cassandra.cluster import Cluster
cluster = Cluster(["demo-db-1", "demo-db-2", "demo-db-3"])
cass = cluster.connect()
```