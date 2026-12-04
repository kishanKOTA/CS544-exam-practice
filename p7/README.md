# P7 (3% of grade): Kafka, Stock Price Data

## Overview

In this project, you will simulate a scenario where high-frequency stock price data is received from multiple tickers (AMZN, NVDA, TSLA, etc). These price records are inserted into a MySQL database. Once stored, a Python program acting as a Kafka *producer* reads the records from the database and streams them into a Kafka topic. Then a second Python program, functioning as a Kafka *consumer*, subscribes to the topic, consumes the incoming data, and writes it into Parquet files. These files are stored via Hadoop Distributed File System (HDFS) for scalability and long-term storage. Although you are not required to build it in this project, these Parquet files are intended to support future analytical tasks, such as generating a web-based dashboard.

![alt text](diagram.png)

For simplicity, we use a single Kafka broker instead of a cluster. A single producer generates stock price ticks in an infinite loop, sleeping 0.01 seconds between each tick. Consumers run as separate processes from the same Python program.

Learning objectives:
* write code for setting up Kafka producers and consumers
* apply streaming techniques to achieve "exactly once" semantics
* use manual and automatic assignment of Kafka topics and partitions

Before starting, please review the [general project directions](../projects.md).

## Clarifications/Corrections

* none yet

## AI Usage

Feel free to use opencode with Gemini (as in P2; see the [opencode setup directions](../p2/README.md#opencode-setup)), or whatever other AI
tooling you prefer, on any part of the project.  Make sure you understand all your code, asking
followup questions to your model if anything doesn't make sense
(otherwise you won't learn much!).

## Setup

Copy the starter files from the `p7` directory in the main repo to your project repo:

```bash
cp -r src Dockerfile.hdfs Dockerfile.kafka Dockerfile.namenode \
  Dockerfile.datanode Dockerfile.mysql docker-compose.yml \
  <YOUR PROJECT REPO>/
cd <YOUR PROJECT REPO>
git add src Dockerfile.hdfs Dockerfile.kafka Dockerfile.namenode \
  Dockerfile.datanode Dockerfile.mysql docker-compose.yml
git commit -m 'starter code'
```

Several Dockerfiles depend on `p7-hdfs` as a base image, so build it first:
```
docker build . -f Dockerfile.hdfs -t p7-hdfs
```

Set the project name and bring up the cluster:

```bash
export PROJECT=p7
docker compose up --build -d
```

The compose file starts a Kafka broker, a MySQL server, an HDFS namenode, and 3 HDFS datanodes. The Kafka service mounts the `src` directory, so you do **not** need to rebuild or restart containers when you edit your Python code — just re-run your program.

In this project, you'll be creating three programs in the `src` directory:
1. `producer.py`
1. `debug.py`
1. `consumer.py` 
 
You can launch these in the same container as Kafka using: 

`docker exec -it -w /src p7-kafka python3 <name_of_program>`

This will run the program in the foreground, making it easier to debug. Note that the 3 programs you write will run forever, or until manually killed.

## Price Generation (*price_generator.py*)

Using the provided `price_generator.py` file, you will infinitely generate daily stock price data starting from 2000-01-01 for a set of tickers and insert these price records into a MySQL database, specifically into a `stock_prices` table within the `CS544` database.

### Running in Background

To run the price generator in the background indefinitely use:

```
docker exec -d -w /src p7-kafka python3 price_generator.py
```

To verify records are being stored in the DB, connect to the SQL container and directly query the table (review P4 if needed):

**Hint**: To connect to the DB (name: `CS544`, password: `abc`) in the terminal you can use: `mysql -u root -pabc CS544`

   ```mysql
        mysql> select * from stock_prices limit 10;
        +----+--------+------------+--------------------+
        | id | ticker | date       | price              |
        +----+--------+------------+--------------------+
        |  1 | AAPL   | 2000-01-01 |  150.4601454295532 |
        |  2 | MSFT   | 2000-01-01 |  120.6125202433007 |
        |  3 | GOOG   | 2000-01-01 |                600 |
        |  4 | AMZN   | 2000-01-01 |                600 |
        |  5 | TSLA   | 2000-01-01 |  221.9121965209301 |
        |  6 | NFLX   | 2000-01-01 |  297.3766228429236 |
        |  7 | META   | 2000-01-01 | 200.17223579997895 |
        |  8 | NVDA   | 2000-01-01 | 180.18848129898888 |
        |  9 | I      | 2000-01-01 |                 50 |
        | 10 | J      | 2000-01-01 |                 10 |
        +----+--------+------------+--------------------+
        10 rows in set (0.00 sec)
   ```

## Part 1: Kafka Producer (*producer.py*)

### Topic Initialization

Create a `src/producer.py` that attempts to delete any prior topic
named `stock_prices` (an `UnknownTopicOrPartitionError` exception will
be raised and can be caught/ignored if it doesn't exist), then creates
a new topic with the same name (`stock_prices`) with 4 partitions and
1 replica.  If a previous topic is deleted, sleep for 3 seconds before
attempting to create the new one.


### Reading records from database

When we run the tester on your project, the prefix for your compose
containers will not be "p7", so use the `PROJECT` environment variable
to construct the correct `<PROJECT>-mysql-1` name for connecting to
the MySQL database.

Write code to read price records from `stock_prices` table
indefinitely, using sqlalchemy. You will send this data to Kafka
in the next step.  The `id` column is consecutive in the DB and always
increasing, so whenever you send a query to the DB asking for more
rows, only request rows with an `id` greater than the previously
greatest `id` seen.

You do NOT need to worry about the producer crashing and restarting
(you do not need to checkpoint the ID anywhere).

### Sending price reports via Kafka

Create a `KafkaProducer` with the following requirements:
1. Use a setting so that the producer retries up to 10 times when `send` requests fail.
2. Use a setting so that the producer's `send` calls are not acknowledged until all in-sync replicas have received the data.

Use the `KafkaProducer` to send the reports to the `stock_prices` topic, with the following requirements:

1. For the Kafka message's `key` use ticker.
2. For the Kafka message's `value`:
    - Encode the message as a gRPC protobuf.  
For this, you'll need to create a protobuf file `report.proto` in `src` 
with a `Report` message having the following fields, and compile it to get 
a `report_pb2.py` file (review P2 for how to do this if necessary):
      * string **date** (format "YYYY-MM-DD"): Date of the observation
      * double **price**: Stock price for that date
      * string **ticker**:  Stock ticker symbol (MSFT, NVDA, etc.)
    - Use a `.SerializeToString()` call to convert a protobuf object to bytes (not a string, despite the name)

Compile your proto file with this command (re-run whenever you change `report.proto`):

```
docker exec -it -w /src p7-kafka python3 -m grpc_tools.protoc -I=. --python_out=. report.proto
```

You will submit the compiled `report_pb2.py` along with your other source files.

### Running in Background

When your producer is finished, consider running the producer in the background indefinitely:

```
docker exec -d -w /src p7-kafka python3 producer.py
```

## Part 2: Kafka Debug Consumer (*debug.py*)

Create a `src/debug.py` program that initializes a `KafkaConsumer`. This consumer should:

- be in a consumer `group_id` named "debug".
- subscribe to the `stock_prices` topic; let the broker automatically assign the partitions.
- NOT seek to the beginning. The consumer should loop over messages forever, printing dictionaries corresponding to each message, like the following:

```
...
{'ticker': 'AMZN', 'date': '2001-05-04', 'price': '209.0088', 'partition': 1}
{'ticker': 'TSLA', 'date': '2001-05-04', 'price': '205.6900', 'partition': 3}
{'ticker': 'NFLX', 'date': '2001-05-04', 'price': '198.4718', 'partition': 0}
{'ticker': 'META', 'date': '2001-05-04', 'price': '206.5829', 'partition': 0}
...
```

Use your `debug.py` to verify your Kafka producer is writing to the stream as expected using:
```
docker exec -it -w /src p7-kafka python3 debug.py
```

## Part 3: Kafka Consumer (*consumer.py*)

Now, you'll write a `src/consumer.py` script to read data from 1 partition only and to save it into Parquet format via HDFS storage.

This Kafka consumer should use manual partition assignment.  For example, if it is launched as:

`docker exec -it -w /src p7-kafka python3 consumer.py 0`

Then it should assign partition 0 to the `stock_prices` topic.  Similarly, with `consumer.py 2`, it would read from partition 2 only.

Feel free to start with the following code:

```python
# consumer.py
import os, sys
from kafka import KafkaConsumer, TopicPartition
from subprocess import check_output

os.environ["CLASSPATH"] = str(check_output([os.environ["HADOOP_HOME"]+"/bin/hdfs", "classpath", "--glob"]), "utf-8")

broker     = 'localhost:9092'
topic_name = 'stock_prices'

def main():
    if len(sys.argv) != 2:
        print("Usage: python consumer.py <partition_number>")
        sys.exit(1)
    partition_id = int(sys.argv[1])

    # TODO: Create KafkaConsumer using manual partition assignment

if __name__ == '__main__':
    main()
```

Your consumer should programmatically create the `/data` directory in HDFS if it doesn't already exist before writing any files.

Your consumer should write one Parquet file to the data directory in HDFS each time `.poll` returns data. Use the following nomenclature for the Parquet: `partition-N-batch-M.parquet`, where N is the partition number and M is the batch number starting with 0.  The batch number should increase by 1 each time `.poll` returns.

Note: `KafkaConsumer` has a `max_poll_records` setting (default 500) that caps how many records a single `.poll` call can return.

**Hint**: the timeout passed to `.poll` is only a maximum wait; `.poll` returns as soon as any records are available, so your batches may be very small (a few rows).  It is more efficient to have fewer big Parquet files than many small ones, so consider passing `fetch_min_bytes` and `fetch_max_wait_ms` when creating your `KafkaConsumer` to make the broker wait to accumulate more data before responding.

The Parquet files should have 3 columns corresponding to the columns of your protobuf messages (use the same names).

If the Parquet file you're attempting to write already exists, overwrite it.

We have already pre-installed pyarrow and pandas for you; feel free to use them to arrange the message data in tabular format for writing to Parquet/HDFS.

**Hint**: To view the contents of a directory in HDFS you can use: `docker exec -it p7-kafka hdfs dfs -ls hdfs://boss:9000/data/`

```bash
hdfs://boss:9000/data/partition-0-batch-0.parquet
hdfs://boss:9000/data/partition-0-batch-1.parquet
hdfs://boss:9000/data/partition-0-batch-2.parquet
```

## Part 4: Consumer Crash Recovery

### Checkpointing

In addition to the Parquet data, your consumer should write the current batch number and the partition read offset to a JSON file named `/src/partition-N.json`. We store checkpoints on the local filesystem for simplicity, based on the assumption that a restarted consumer will run on the same machine. If we wanted to support restart on a different machine, we would write checkpoints to HDFS instead.

You can get the offset with a `consumer.position(????)` call.  Write the batch number as a top-level key in your JSON file, alongside offset data, like this:

```json
{
    "batch_id": 19, 
    "offset": 10000
}
```

If `/src/partition-3.json` contains the above, the contents mean that `hdfs://boss:9000/data/partition-3-batch-19.parquet` is the latest Parquet file successfully written for partition 3.

Be sure you write the checkpoint file AFTER writing the Parquet.  The checkpoint guarantees that all files with the given batch and before are valid.

### Restart

When your consumer starts, it should check whether the JSON file exists
with the offset corresponding to its assigned partition. If it exists, it should load that data, and seek to the previous offset, like this:

```python
consumer.seek(????)
```

If no previous JSON file was written, seek to offset 0 before reading any messages.

### Reading Parquet Files

You are not required to write a program to read the Parquet files for this project, but it is helpful to think about how it should be done.  Imagine this happens:

1. consumer.py writes half a Parquet file, hdfs://boss:9000/data/partition-0-batch-100.parquet, and crashes before finishing it.
2. checkpoint wasn't written because we write the Parquet first, and we crashed during that step
3. a reader wants to treat all the Parquet files as a big table and take the average price.

If the reader reads the "100" file, it will fail, because that file is corrupt (partially written).  Instead, the reader should read the checkpoint file first, in which the last `batch_id` will be 99.  The reader should just read Parquet files 0-99 (inclusive) for partition 0, ignoring anything beyond that.

In class, we emphasized the importance of atomically writing data and consumer offsets together.  Although the checkpoint JSON files and Parquet files are separate, readers will not look at Parquet files past the `batch_id` in the checkpoint which is written together with `offset`.

Another concern is corrupting the checkpoint file if we crash in the middle of writing it.  It would be best to atomically replace an OLD checkpoint file with a NEW checkpoint file.  You can read about how to atomically update files with [rename](https://docs.python.org/3/library/os.html#os.rename), but atomic checkpoint writes are NOT required for the purposes of this project.

## Submission

All your code should be in a directory named
`src` within your repository.

We should be able to run the following on your submission to build and
run the required image:

```
# To build the base image
docker build . -f Dockerfile.hdfs -t p7-hdfs

# To start all services, including the kafka broker
export PROJECT=p7
docker compose up --build -d

# To run the price generator program
docker exec -d -w /src p7-kafka python3 price_generator.py

# To run your producer program
docker exec -d -w /src p7-kafka python3 producer.py

# To run your debug program
docker exec -it -w /src p7-kafka python3 debug.py

# To run your consumer program (for partition 0)
docker exec -it -w /src p7-kafka python3 consumer.py 0

# To run your consumer program (for partition 2)
docker exec -it -w /src p7-kafka python3 consumer.py 2
```

Verify that your submission repo has a structure with at least the
following files committed:

```
.
└── src
    ├── producer.py
    ├── debug.py
    ├── consumer.py
    ├── report.proto
    ├── report_pb2.py
```

## Testing

The P7 tester is available as of **2026-11-29** in **autobadger 2.5.4**.

Activate your Python 3.12+ virtual environment, then install or update
`autobadger` from the official repository:

```bash
python3 -m pip install --upgrade "git+https://git.doit.wisc.edu/cdis/cs/courses/cs544/tools/autobadger.git@master"
autobadger --info
```

Check that `autobadger --info` reports version **2.5.4** or newer.

Stop any manually started P7 stack before testing to free memory. From your
P7 project directory (containing `docker-compose.yml` and `src/`), run:

```bash
autobadger --project p7 --verbose
```

The tester builds and starts its own Docker stack and launches the price
generator, producer, debug consumer, and partition consumers automatically.
It checks the Kafka/MySQL/HDFS pipeline, Parquet output, and crash recovery.
Testing recreates the Kafka topic and resets the generated
`src/partition-N.json` checkpoints; save copies first if you want to keep them.
