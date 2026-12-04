# P6 (3% of grade): Cassandra Stock App

## Overview

In this project, you will port a working Flask + MySQL stock price application to Apache Cassandra. You will think carefully about how relational schema design (primary/foreign keys, JOINs, GROUP BY) translates to Cassandra's data model (partition keys, clustering keys, static columns, and client-side aggregation). You will also explore how Cassandra's replication and quorum settings affect availability and consistency.

Learning objectives:
* translate a relational schema with foreign keys into a Cassandra table using static columns
* implement a REST API backed by Cassandra using the Python `cassandra-driver`
* write pytest-based integration tests against a running Flask server
* reason about replication factor, read quorum (R), and write quorum (W) to achieve fault-tolerant reads

Before starting, please review the [general project directions](../projects.md).

## Corrections/Clarifications

* Nov 15: autobadger 2.5.2 is released for P6.
* Nov 21: increased health check intervals to decrease CPU load

## AI Usage

We recommend opencode with Gemini (as in P2), and the directions below give some ideas for how to use it, but you may use whatever AI tooling you prefer, on any part of the project.  Make sure you understand all your code, asking followup questions to your model if anything doesn't make sense (otherwise you won't learn much!).

## Setup

Copy the starter files from the `p6` directory in the main repo to your project repo:

```bash
cp -r mysql cassandra Dockerfile.server1 Dockerfile.server2 \
  docker-compose.yml \
  server1.py server2.py rest_test.py port.sh \
  <YOUR PROJECT REPO>/
cd <YOUR PROJECT REPO>
git add mysql cassandra Dockerfile.server1 Dockerfile.server2 \
  docker-compose.yml \
  server1.py server2.py rest_test.py port.sh
git commit -m 'starter code'
```

Set the project name and bring up the starter app:

```bash
export PROJECT=p6
docker compose up --build -d -t 0
```

The compose file starts two databases: MySQL (one container) and Cassandra (3 worker containers).
Two servers will implement the REST API, but will use either MySQL (server1.py) or Cassandra (server2.py).
The MySQL version is given to you.  Your job is to understand that code, and port it to Cassandra.

## Part 1: Code Exploration and Testing

Exploring tables and reading code is a useful skill.  You will now explore the MySQL database and server1.py implementation.

You will also write some tests for server1.py.  Your test suite will help you evaluate server2.py, since that will implement that same REST interface.

### Manual Testing

Explore the starter app with curl:

```bash
# Create a company
curl -X POST http://localhost:$(bash port.sh ${PROJECT}-server1-1)/prod/api/companies/AAPL \
  -H "Content-Type: application/json" \
  -d '{"name":"Apple Inc.","sector":"Technology"}'

# Record a trading day
curl -X POST http://localhost:$(bash port.sh ${PROJECT}-server1-1)/prod/api/companies/AAPL/records/2024-01-02 \
  -H "Content-Type: application/json" \
  -d '{"high":188.0,"low":184.0}'

# Read it back
curl http://localhost:$(bash port.sh ${PROJECT}-server1-1)/prod/api/companies/AAPL/records
```

### Exploring Tables

Connect to MySQL interactively:

```bash
docker exec -it ${PROJECT}-mysql-1 mysql -pacid
```

Then try these queries:

- `SHOW DATABASES;`
- `USE prod;`
- `SHOW TABLES;`
- `DESCRIBE companies;`
- `DESCRIBE stocks;`
- `SELECT * FROM companies LIMIT 10;`
- `SELECT * FROM stocks LIMIT 10;`

Note, we have two different databases, prod (production) and test.  This lets your test suite (below) add/update rows without interfering with actual data.

### Exploring Code

Use AI to understand the Flask server code.  If you're using opencode, start it as you did in P2 (see the [opencode setup directions](../p2/README.md#opencode-setup)):

```
opencode --model google-vertex/gemini-3.8-flash
```

Ask questions like these to understand the app (using `@` to point it at `server1.py`):

- `What REST API endpoints does @server1.py expose, and how do they map to the MySQL tables?`
- `How does the /prod vs /test URL prefix determine which database is queried in @server1.py?`

### Test Suite

Now you will write tests in `rest_test.py` using the pytest framework so you can evaluate both your MySQL and Cassandra implementations.

A starter `rest_test.py` is provided with one example test.  You will run it inside the server1 container.  Because `rest_test.py` is baked into the image, you should usually rebuild before running the tests, in case you changed it:

```bash
docker compose up --build -d -t 0 --no-deps server1
docker exec ${PROJECT}-server1-1 python3 -m pytest rest_test.py -v
```

The `--no-deps` flag tells Compose to only rebuild/restart the named service, skipping its dependencies (MySQL, Cassandra, etc.) which are already running and slow to restart.

You don't need to hand it in, but create a helper script for running these called `run_tests.sh`:

```bash
export PROJECT=p6
docker compose up --build -d -t 0 --no-deps server1
docker exec ${PROJECT}-server1-1 python3 -m pytest rest_test.py -v
```

Write at least six tests (including the one already provided), corresponding to the six REST calls.  Later, you will run the same tests inside server2 to verify your Cassandra implementation.

With some prompting, AI-based tools can write very useful tests.  Consider using AI to write at least some of your tests.  Here are some prompt ideas that might help get you started:

* `Which REST endpoints in @server1.py are covered by tests in @rest_test.py, and which are not?`
* `You can run the tests with "bash run_tests.sh".  Run them now.  Do not change any code unless I tell you to.`
* `Add a test for POST /<db>/api/companies/<ticker>/records/<date>.  It should create a company, then post 2 different dates.  Assert response has correct values.  Then the second date again, to test upsert behavior.`

Keep doing this until you have at least one good test for each endpoint.

Tips:
* LLMs seem to like to write tests that will pass, even if the code is wrong, so you'll get better results if you give some guidance to test specific things (rather than "just write a test for each endpoint").
* It is very useful for LLMs to know how to run your tests because then they can automatically do so after making a code change

## Part 2: Cassandra Schema

The MySQL server has "prod" and "test" **databases**, with the same tables.  The Cassandra equivalent is two **keyspaces** named "prod" and "test".  These should use 3x replication with the simple strategy.

The "main" of server2.py should create these keyspaces, and whatever table(s) you believe necessary to achieve an equivalent of the server1.py implementation based on MySQL.  Remember that Cassandra is not relational (foreign keys from one table to primary key in another).  But you can distinguish between columns **per row** (regular columns) and columns **per partition** (static columns).

Note: feel free to brainstorm with AI about the Cassandra schema, but think carefully about this yourself, based on what we've learned in class.  Gemini was giving me some bad ideas without enough human nudging, seemingly because it didn't think to use STATIC columns where they would be natural.

After making a change to server2.py, you will want to test your changes without restarting Cassandra, which is slow.  You can run this to just redeploy your server:

```
docker compose up --build -d -t 0 --no-deps server2
```

You can decide how to handle existing Cassandra keyspaces/tables on startup (skip creation, or drop and recreate).

## Part 3: REST API

You'll implement the six REST endpoints for `server2.py`, doing Cassandra queries for each as necessary.

If you're using AI, one approach is to first ask it to write stubs for each endpoint which raise or return a "not implemented" error.

Next, ask it to implement each function, one at a time, and run the pytests afterwards.  You might need to tell it how to rebuild and run the tests after each change.  You are also free to implement these functions by hand.

Hints:
* for `GET /<db>/api/companies/<ticker>/records`, make sure to handle the case where there is a company with no corresponding stock records (in Cassandra, if you query from an empty partition, you'll get one result row with partition data and NULL for the other fields)
* for `GET /<db>/api/companies/<ticker>/records/monthly`, Cassandra does not support `GROUP BY` on clustering columns, so you must fetch all rows for the ticker and compute the monthly averages in Python. The response format should be identical to the MySQL version: `[{"month": "YYYY-MM", "avg_high": ...}, ...]`.

## Part 4: Availability

Your application should be available for both reads and writes, even when one worker is down.  Configure `ConsistencyLevel` as necessary to achieve a **read-your-writes** guarantee.

Hint: you can set the default consistency level on the session with `session.default_consistency_level = ConsistencyLevel.___`.  Pick from `ConsistencyLevel.ONE`, `ConsistencyLevel.TWO`, or `ConsistencyLevel.THREE`.

Manually kill a node:

```
docker kill ${PROJECT}-cassandra-2
```

Make sure your app is still functional:

```
docker exec ${PROJECT}-server2-1 python3 -m pytest rest_test.py -v
```

## Submission

Your submission repo should contain the following files:

```
mysql/Dockerfile.mysql
mysql/init.sql
mysql/schema.sql
cassandra/Dockerfile.cassandra
cassandra/cassandra.sh
Dockerfile.server1
Dockerfile.server2
docker-compose.yml
server1.py
server2.py
rest_test.py
port.sh
```

We must be able to run your server like this:

```bash
export PROJECT=p6
docker compose up --build -d -t 0
```

And run your tests like this:

```bash
docker exec ${PROJECT}-server2-1 python3 -m pytest rest_test.py -v
```

## Tester

Update autobadger to version 2.5.2 and run P6 tests locally using:

`autobadger --project p6 --verbose`