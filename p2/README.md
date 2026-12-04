# P2 (3% of grade): Distributed Property Lookup Service

## Overview

In this project, you'll work with a multi-container application for
looking up property addresses in Madison.  You'll have multiple
containers serving the dataset, so that if one fails, the system will
remain available.  You'll also have multiple caching containers that
will serve REST requests and minimize load on the dataset.

In this project, there is already a legacy dataset backend, written in
Java.  You are not expected to know Java.  With the help of AI, you
will port this code to Python.

Learning objectives:
* tolerate failures with retries
* implement an LRU cache
* implement new gRPC calls
* generate and review code with AI assistance
* port code between languages (Java → Python)

Before starting, please review the [general project directions](../projects.md).

## Corrections/Clarifications

- Sept 29: autobadger 2.3.0 is released for P2. See the Tester section.

## AI Usage

Parts 1 and 2 tell you to write the code yourself, without AI.  Part 3 instructs you how to use opencode with Gemini to implement part of the project.

These are recommendations to help you learn.  You can use any tool on any part of the project.  Some tools can easily complete this project with no human intervention.  You probably won't learn much if you approach the project that way.

Regardless of how you plan to use AI, I recommend you set aside some amount of time to spend on this project (e.g., a few hours), to learn as much as you can.  This is analogous to how you might set aside some time to spend reading a textbook, even if there are no points for reading, and one could simply skim (without learning much).

## Setup

There is quite a bit of starter code for this project.  You will need
to copy it from our main semester repo to your cloned project repo.

Go to the `p2` directory in the main repo, then run the following (replacing `<PROJECT REPO>` with the path to where you cloned your repo):

```
cp -r property.proto property-original.proto src build.gradle \
  settings.gradle cache.py parcel_lookup.py Dockerfile.java-dataset \
  Dockerfile.cache Dockerfile.python-dataset docker-compose.yml \
  addresses.csv.gz port.sh <PROJECT REPO>
cd <PROJECT REPO>
git add property.proto property-original.proto src build.gradle \
  settings.gradle cache.py parcel_lookup.py Dockerfile.java-dataset \
  Dockerfile.cache Dockerfile.python-dataset docker-compose.yml \
  addresses.csv.gz port.sh
git commit -m 'starter code'
```

Now, look at the docker-compose.yml file, and run this:

```
export PROJECT=p2
docker compose up --build -d -t 0
```

Things to note:
* this compose file specifies how to build the three Docker images needed for the project (look at the `dockerfile` fields), and the `--build` option tells compose to do the builds if anything has changed
* the `-t 0` option says to immediately replace existing containers if you want to update your code, without waiting
* all the port forwarding options specify 5000 as the port inside a container, but we do not specify what VM port should forward to this.  Compose will pick for you

Run `docker compose ps -a`.  You should see 3 cache containers with starter code and 2 dataset containers, based on Java.  The Python-based dataset servers will have exited because the code for them is not written yet (that will be your job!).

Determine the port number (VM side) for one of the cache containers, and send it a request for parcel `070922106137`:

```
curl localhost:<PORT>/parcelnum/070922106137
```

For your convenience, we provide a small script (port.sh) for looking up the external port number for one of your containers, because it may change each time.  You can use backticks to run the script to get the port number, then immediately use it in a curl command.  For example, you could do the following (change your container name as necessary):

```
curl localhost:`./port.sh p2-cache-1`/parcelnum/070922106137
```

You should get `{"addrs":["1308 W Dayton St"],"error":"","source":"1"}`.  This indicates parcel number 070922106137 corresponds to "1308 W Dayton St" (Union South!).

Note that many land parcels will have multiple addresses associated with them (for example, apartment buildings with many units).

For testing purposes, you may wish to bypass the cache, and fetch data from the dataset directly.  Note that these communicate via gRPC (not REST), so you will need a special program, which we provide (`parcel_lookup.py`), for making the gRPC call:

```
python3 parcel_lookup.py localhost `./port.sh p2-java-dataset-1` 070922106137
```

To run the above outside of a container, you need to create a Python venv, install the gRPC/protobuf packages, and build the proto file.  Reference Dockerfile.python-dataset for how to do this (and match versions).

## Part 1: Load Balance and Retry

Write code for this part by hand, without AI code gen, in cache.py.

In cache.py, we have one stub corresponding to the server in java-dataset-1.  Create a second stub corresponding to the other Java dataset server, and keep track of which stub received the previous request.  Alternate between them to balance the load between the dataset servers (this is called *load balancing*).  The "source" field should indicate whether our result is from `java-dataset-1` ("1") or `java-dataset-2` ("2").

You should always think carefully about the different ways code can fail.  Ask: should we propagate an error (so it is more clear what went wrong)?  Can we handle the failure somehow?

Look at cache.py, and observe there are three broad cases to consider:
1. we get a gRPC response from the server, but the failed flag is True
2. the gRPC call produces a gRPC-specific exception (browse this repo to learn what the exception is, and how to catch it: https://github.com/avinassh/grpc-errors/tree/master/python)
3. the gRPC call produces a different kind of exception

For (3), convert the exception to a str and return it in the "error" field of the JSON response.

For (2), try the gRPC request one more time, to the other dataset server.  If that one fails too, return "grpc error" in the "error" field of the JSON response.  With retry, the "source" should reflect the most recent dataset attempted, regardless of whether the attempt succeeded.

Verify your work manually before proceeding:
1. repeatedly make requests with curl to one of the cache servers.  Make sure the "source" field alternates between the stubs.
2. use `docker kill` to kill one of the dataset containers.  Make sure the "source" always indicates we're getting a response from the healthy server
3. kill the other dataset and make sure we get the expected "grpc error"

**Commit and push to GitLab before going to the next part!**

## Part 2: LRU Caching

Write code for this part by hand, without AI code gen.

Implement an LRU cache of size 6 in `cache.py` for the `parcel_lookup` function.  If there is a parcel number in the cache, we should use the cache ("source" will be "cache") instead of making a request to a dataset server.  Never cache an error, meaning that if you have a cache miss, and then fail to get a valid result from any dataset server, you shouldn't add anything to the cache.

**Commit and push to GitLab before going to the next part!**

## Part 3: Port Java Backend to Python

"Porting" is moving code/software to another platform/system.  You will port the Java implementation of the dataset backend to Python, before making improvements in the next part.  You might know some Java, but for this project it is actually great if you do not, as you will use AI to understand the existing code and help with new implementation.

### opencode Setup

We will use **opencode** with **Gemini 3.8 Flash**, running through
Google Vertex AI so that it bills against your GCP educational
credits.  Follow the [Vertex AI setup directions](../vertex-setup.md)
now.  You only need to do this once for the whole semester.

After `cd`ing to the directory where you cloned the repo for your
project, start opencode like this:

```
opencode --model google-vertex/gemini-3.8-flash
```

**Hint:** Gemini sometimes stops early with the error "Requests ending with a model turn are not supported", and opencode does not automatically retry.  If this happens, just type "continue" (or similar) to have it pick up where it left off.

### Reviewing Changes

opencode edits files directly in your working directory, and it does
NOT make git commits for you -- that is your job.  You may not like the
code that gets written, so review it before committing.

After opencode makes some changes, see what changed:

```
git diff
```

`git diff` shows changes that have not been staged yet.  Once you have
staged something with `git add`, it no longer shows up in `git diff`,
so you only see what opencode changed since your last review.

When the changes look good, add, commit, and push (committing often is
a good practice):

```
git add <files>
git commit -m '<message>'
git push
```

**Hint:** If you would rather review code as you go, you can make opencode ask for your approval before each edit.  Run this before starting opencode:

```
export OPENCODE_CONFIG_CONTENT='{"permission":{"edit":"ask"}}'
```

### Java Implementation

Start opencode, and use it to explore the Java implementation.  We will
not be editing the Java implementation, so you are only asking
questions in this section -- do not let it change anything yet.

Point it at the relevant files with `@` and ask it to explain the code to you.

**Example prompt:** `What are the functions in @src/main/java/DatasetServer.java, and what do they do?`

You can also ask opencode for a code review.

**Example prompt:** `Review the Java dataset implementation.  How can it be improved?`

Note that it might enthusiastically offer to improve the code, but decline (we're just practicing AI-based code review at this point).

One key weakness of the Java implementation is hardcoding of the column numbers (instead of using column names).  Did opencode identify that?  If not, see if you can prompt further to specifically explore corner cases or hardcoding.  With better prompts, you can get better feedback.  You are encouraged to seek such AI feedback on your own code as well.

When porting to Python (next section), you will ask opencode to use column names instead of hardcoding column indexes.  However, unless it inspects the data file, it will probably "hallucinate" what columns are there, basically guessing names.  Getting better generated code usually involves giving the model better context, in this case the header line.  The file is compressed, but opencode can run a command to extract this info if you approve it:

**Example prompt:** `run a command to see the first 5 lines of addresses.csv.gz`

You can ask follow-up questions to make sure it inferred what it was supposed to from the context provided:

**Example prompt:** `List the column names in the file`

### Python Implementation

Getting good code generation from tools like opencode often depends on giving it the right context.  You have already given it two pieces of context: a Java implementation, and the format of the addresses file.

A third piece of context is an example of what you want for the "boilerplate" code (the generic gRPC setup stuff).  For example, you would not want it to generate gRPC code that uses multiple threads (`max_workers>1`) because you have not learned about threads yet.  Ask opencode to read an example gRPC program from lecture: `https://git.doit.wisc.edu/cdis/cs/courses/cs544/f26/main/-/raw/main/lec/grpc/calc/server.py?ref_type=heads`.

Tips:
* The model will not do well if it reads an HTML page, which is why we linked to the raw file above.  If you want it to read other files on GitLab, click the "Open raw" button to get a better URL to pass to it
* If a website is blocking the request, you could always use `wget` yourself to download the resource, and then ask opencode to read the local file

Now that you have all the relevant context (Java code, CSV format, gRPC boilerplate), write a prompt asking opencode to generate a `dataset.py` file with the same behaviour as the Java program, but that uses column names instead of column indexes.

The first generated code is unlikely to be ideal.  You should give further instructions until you feel you own the code, or at least ask opencode to justify things it did that don't make sense to you.  Just accepting code you don't understand is "vibe coding" (not our approach in 544), and if you vibe code, debugging will be a nightmare for you when something inevitably goes wrong.

**Tip:** With AI, generating code is fast, but reading and checking code is slow.  Thus, getting code that does things in a way that makes sense to you, using packages/modules you are familiar with, will make the hard part somewhat easier.  So even if AI generates code that seems to work, you should provide it feedback until you personally are comfortable with the code.  For example, if you have used `pandas` a lot, you should consider directing opencode to implement `dataset.py` using pandas.

Update `Dockerfile.python-dataset` as necessary to run your new implementation by default when a container starts.

### Cache Updates

Make `cache.py` flexible so that it uses either the Java or Python
dataset backend based on the `DATASET_IMPLEMENTATION` environment
variable.  When set to `JAVA` (the default), the cache should connect
to the `java-dataset` service; when set to `PYTHON`, it should
connect to the `python-dataset` service.

You should be able to connect the cache layer with your new dataset implementation like this:
```
export DATASET_IMPLEMENTATION=PYTHON
docker compose up --build -d -t 0
```

Verify that your Python dataset produces the same results as the Java
one by making the same curl requests from earlier parts.  For example, you could check that the Java and Python implementations return the same result for parcel 070922106137:

```
python3 parcel_lookup.py localhost `./port.sh p2-java-dataset-1` 070922106137
python3 parcel_lookup.py localhost `./port.sh p2-python-dataset-1` 070922106137
```

A good (but optional) thing to do would be to write a small test tool that makes sure the Python and Java implementations return the SAME results for EVERY parcel in addresses.csv.gz.  Writing little tools like this is easier than you think, because AI can get it right quickly.  Most people are using AI to go faster, but if you use it to create more validation tools, you'll be using AI tools to produce higher quality software (not "AI slop").

You should also run some curl commands to the cache to make sure it works with your new backend.  Think about how to verify the cache is actually communicating with your new backend (not the Java one), otherwise your manual testing will be misleading.

**Commit and push to GitLab before going to the next part!**

## Part 4: New End-to-End Features

In this section, you will add two new features: lookup by zip code and better error messages.  You can decide to write some or all yourself, or use opencode with Gemini 3.8 Flash for this part.

### Lookup By Zip

In addition to the parcelnum endpoint, users should be able to look up addresses by zip code, like this:

```
curl localhost:<PORT>/zip/53706
```

Update the various files as necessary so that this returns all addresses (in the same format as with parcel lookup).  You are not required to implement the advanced functionality of `parcelnum` (round robin, retry, and caching), though it is nice if you do (the tester should accept with or without these).  You have flexibility regarding what the gRPC communication looks like between the cache and dataset.

### Error Handling

Update `AddressResponse` in property.proto so that we get rid of `failed` and add an `error` string field instead.  The field will be empty (to indicate no error) or provide a message describing the nature of the error.

Requirements:
* dataset.py should return a "no addresses found" error when a lookup matches no addresses; you can choose the specific error message for other scenarios
* be VERY careful when removing and adding fields in a protobuf.  Your cache layer needs to still work with the Java dataset, which will use the old/original version of the protobufs found in `property-original.proto` (you may not change that one).  Backwards compatibility is tricky.

## Submission

Read the directions [here](../projects.md) about how to create the
repo.

You must be able to clone your repo to a fresh directory, and
bring it up like this:

```
export PROJECT=p2
export DATASET_IMPLEMENTATION=PYTHON
docker compose up --build -d -t 0
```

And then use `curl` to use your caching layer or `parcel_lookup.py` to
bypass caching and interact with your dataset layer directly.

We will copy in the `docker-compose.yml`, `addresses.csv.gz`,
`property-original.proto`, and `DatasetServer.java` files, overwriting
anything you might have changed.

## Tester

Sept 29: autobadger 2.3.0 is released! Try `autobadger --project p2 --verbose` on your VM to debug.
