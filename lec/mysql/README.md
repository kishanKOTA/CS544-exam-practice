# Launch MySQL In Docker

```bash
docker run -d -m "1g" -p 127.0.0.1:3306:3306 -v ./shared:/shared -e MYSQL_DATABASE=cs544 -e MYSQL_ROOT_PASSWORD=abc mysql
```

# Starter Code

```python
# Connect
from sqlalchemy import create_engine, text
engine = create_engine("mysql+mysqlconnector://root:abc@127.0.0.1:3306/cs544")
conn = engine.connect()

# Magic
from IPython.core.magic import register_cell_magic

@register_cell_magic
def sql(line, cell):
    return pd.read_sql(cell, conn)

Create a Table
# table: users
# columns: id, name, phone
# name is required
# id uniquely identifies row
conn.execute(text("""
    create table ???? (????)
"""))

Pandas: small tables to SQL
import pandas as pd
url = "https://raw.githubusercontent.com/cfpb/api/master/resources/datasets/hmda/code_sheets/"
df = pd.read_csv(url + "action_taken.csv")
df.to_sql("actions", conn, index=False, if_exists="replace")
df = pd.read_csv(url + "loan_type.csv")
df.to_sql("loan_types", conn, index=False, if_exists="replace")
df = pd.read_csv(url + "loan_purpose.csv")
df.to_sql("purposes", conn, index=False, if_exists="replace")
conn.commit()

Pandas: large table to SQL
import pyarrow as pa
import pyarrow.csv, pyarrow.parquet
t = pa.parquet.read_table("loans.parquet", columns=["lei", "action_taken", "loan_type", "loan_amount", "interest_rate", "loan_purpose", "income"])
# TODO: to_sql with chunking

Query practice (loans example)
# what are all the possible actions?  Practice SELECT/FROM.
# what are the first 10 loans?  Practice LIMIT.
# projection: choosing what columns (SELECT)
# selection: filtering rows (WHERE)
# what are the first 10 interest rates and loan amounts (in thousands)?  Practice SELECT.
# what are the loans for individuals with income over $1 million?  Practice WHERE.
# what are the five biggest loans in terms of dollar amount?  Practice ORDER BY.
# what are the actions taken and types for those loans (show the text, not numbers)?  Practice INNER JOIN.
# what is a loan_purpose that doesn't appear in the loans table?  Practice LEFT/RIGHT JOIN.
# how many rows are in the table?  Practice COUNT(*).
# how many non-null values are in the income column?  Practice COUNT(column).
# what is the average interest rate for loans of type "Conventional"?  Practice AVG.
# how many loans are there of each type?  Practice GROUP BY.
# which loan types appear at least 10,000 times?  Practice HAVING.
```
