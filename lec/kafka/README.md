# Deploy Steps

```
docker build . -t kafka-demo
docker run -d --name=broker -p 5000:5000 -v `pwd`/nb:/nb kafka-demo
docker exec -d broker python3 -m jupyterlab --no-browser --ip=0.0.0.0 --port=5000 --allow-root --NotebookApp.token=''
```

# Starter Code

```python
from threading import Thread, Lock

lock = Lock()
def Print(*args):
    with lock:
        print(*args)

Print("hi")
```
