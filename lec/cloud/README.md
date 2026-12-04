**VM Setup:**  
sudo apt install python3.12-venv  
python3 \-m venv venv  
source ./venv/bin/activate  
pip3 install jupyterlab google-cloud-bigquery google-cloud-bigquery-storage pyarrow tqdm ipywidgets pandas matplotlib db-dtypes bigquery-magics  
launch Jupyter, setup SSH tunnel

**Auth**:  
gcloud auth application-default login \--scopes=openid,https\://www\.googleapis.com/auth/cloud-platform  
[https\://developers.google.com/identity/protocols/oauth2/scopes](https://developers.google.com/identity/protocols/oauth2/scopes)  
gcloud auth application-default revoke

[https\://cloud.google.com/bigquery/pricing\#on\_demand\_pricing](https://cloud.google.com/bigquery/pricing#on_demand_pricing)

**\# standard table**  
LOAD DATA OVERWRITE ????  
FROM FILES(  
    uris=\[????\],  
    format="????"  
)

**\# external table**  
CREATE EXTERNAL TABLE ????  
OPTIONS(  
    uris=\[????\],  
    format="????"  
)

**\# Dataform starter**  
from google.cloud import dataform  
client \= dataform.DataformClient()

sqlx \= """  
config {  
  type: "table OR operations OR ...",  
  name: "????",  
}

QUERY...  
"""

client.write\_file(dataform.WriteFileRequest(  
    workspace="projects/????/locations/????/repositories/????/workspaces/????",  
    path="????",  
    contents=bytes(sqlx, "utf-8")  
))

# Geo

```
# capitol: ST_GEOGPOINT(-89.384107, 43.074715)
# MH: ST_GEOGPOINT(-89.407045, 43.07297)
```

# ML

```python
CREATE OR REPLACE TABLE <dataset>.produce (name STRING);
INSERT INTO <dataset>.produce (name) VALUES
  ('apple'),
  ('banana'),
  ('strawberry'),
  ('carrot'),
  ('broccoli'),
  ('spinach'),
  ('avocado'),
  ('tomato'),
  ('chicken'),
  ('rice');

# practice data 1
import pandas as pd
import numpy as np
df = pd.DataFrame({"x1": np.random.randint(0, 10, 100).astype(float), 
                   "x2": np.random.randint(0, 3, 100).astype(float)})
df["y"] = df["x1"] + df["x2"] + np.random.rand(len(df))

# practice data 2
df = pd.DataFrame({"x1": np.random.choice(["A", "B", "C"], 100), 
                   "x2": np.random.randint(0, 10, 100).astype(float)})
df["y"] = df["x1"].map({"A":1, "B":5, "C":15}) + 2 * df["x2"] + np.random.rand(len(df))
```

https://cloud.google.com/bigquery/docs/reference/standard-sql/bigqueryml-auto-preprocessing#feature-transform
