# P8 (3% of grade): Google Cloud Services

## Overview

In this project, you'll be using four Google cloud services to analyze
a dataset describing all the schools in Wisconsin.  You'll write your
code in Jupyter, which will run on a GCP VM, and you'll upload your
data to a GCS bucket.  You'll use Dataform to create a pipeline that
brings this data (in combination with public geographic data) into a
BigQuery dataset. Finally, you'll use BigQuery to answer questions
about data.

Learning objectives:

- create a **GCP VM** on a public cloud and connect to it via SSH
- create a **GCS bucket** and upload data to it
- write a **Dataform** pipeline to bring data from GCS to BigQuery storage
- write **BigQuery** queries to manipulate geographic data

Before starting, please review the [general project directions](../projects.md).

> **Important:** This project involves quite a bit of cloud setup (GCP VM, GCS bucket, Dataform, BigQuery, auth, etc.).  
> Please **start early**, so you have time to sort out any account, permission, or credit issues.

## Clarifications/Corrections

* Dec 3: autobadger 2.5.5 is released for P8.

## AI Usage

There are no restrictions on AI usage for this project.

This project also uses BigQuery’s `AI.CLASSIFY` function, which relies on the **Agent Platform API**. Before running Q10, ensure that the Agent Platform API is enabled: https://console.cloud.google.com/apis/library/aiplatform.googleapis.com.

## Part 1: Virtual Machine Setup

### Educational Credits 
All CS 544 students were previously provided \$50 in GCP educational credits earlier in the semester.
You should have already claimed these credits for earlier projects. If you were able to use opencode with Gemini before, you are all set and do not need to claim anything again.

If for any reason you did not successfully claim the credits before, or you are unsure whether it worked, please review the following Canvas announcements for instructions: (https://canvas.wisc.edu/courses/531202/discussion_topics/2528556)

### Launch VM
You will create a VM in GCP. Since many of you have done this in CS 320/400, these instructions are brief, but please follow the required configuration below.

#### Required VM Configuration

| Setting | Config Value |
|--------|------|
| Machine type | e2-medium (2 vCPU, 1 core, 4 GB memory) |
| Operating System | Ubuntu 24.04 LTS, x86/64 (**not** Arm64) |
| Boot Disk | Balanced persistent disk, 25 GB |
| Region | us-central1 (Iowa) |


#### Steps to Launch

1. Go to [GCP VM](https://console.cloud.google.com/compute/instances)
*(Compute Engine → VM instances)*
2. Create a new VM with the configuration listed above. For other settings such as firewall, you can keep the default value. If everything is set correctly, your estimated monthly cost should look like this:

![p8-vm-monthly-estimate](p8-vm-monthly-estimate.jpg)

3. Add your public SSH key [here](https://console.cloud.google.com/compute/metadata?tab=sshkeys) *(Compute Engine > Metadata > SSH Keys)* so you can connect to the GCP VM from your laptop.
    - More about SSH keys [here](ssh-keys.md).

4. (Optional) If you're worried about exhausting the free tier and your educational
credits, you might also want to set up a quota [here](https://console.cloud.google.com/iam-admin/quotas).

5. Confirm the GCP VM is running and you can connect to it.

### GitLab
SSH authentication to GitLab is only enabled from machines on the same network (like your CAI VM).  That means you cannot use SSH keys to clone/pull/push your repo while working on your GCP VM. Instead, you will use HTTPS with a password. 

#### Step 1: Set a GitLab Password
Set a strong password [here](https://git.doit.wisc.edu/-/user_settings/password/edit) *(Click your avatar in the top-left sidebar in GitLab, go to Preferences → Password)*. You'll use this password whenever pulling or pushing through the HTTPS URL.
#### Step 2: Clone Using the HTTPS URL
When cloning your repository to the VM, make sure you select the HTTPS address (not SSH).

Fallback: If you're running into trouble, a short-term solution is to have your repo on a different machine (your laptop, or CAI VM) and then `scp` files around as necessary.

### GCP Authentication
You'll also need to give your GCP VM permission to access BigQuery. You can do so by pasting the following into the
terminal on your VM and following the directions. **Please read the following cautions before running this command.**
```
gcloud auth application-default login --scopes=openid,https://www.googleapis.com/auth/cloud-platform
```

#### Caution

1. While running the command, it will ask you to paste some link to your browser. If you have multiple Google accounts in your browser, and do not want this to select the default one, then do the following:
   - paste the link in an **incognito mode**
   - login to the Google account of your choice
2. Be careful, because if a malicious party were to gain access to your
   VM, they would have free access to all your cloud services. For example, if your Jupyter is listening publicly (i.e.,
   0.0.0.0 instead of localhost) and you have a weak password (or no
   password), someone could gain access to your VM, and then these other
   resources.
3. You may need to run this command again if you run into an error like "Reauthentication is needed".
4. If you encounter an authentication error when running the gcloud auth command, wait a bit and try again. 

When you're not actively working, you may want to revoke (take away)
the permissions your VM has to minimize risk:

```bash
gcloud auth application-default revoke
```

### Jupyter Setup
Set up a Python `venv` for this project and install some packages:

```shell
sudo apt install python3-venv
python3 -m venv venv
source venv/bin/activate
pip3 install jupyterlab google-cloud-bigquery google-cloud-bigquery-storage bigquery-magics pyarrow tqdm ipywidgets pandas matplotlib db-dtypes pandas-gbq google-cloud-dataform google-cloud-storage
```

With your `venv` still active, run:

```bash
python3 -m jupyterlab --no-browser
```
Hint: Carefully read the startup log; you can find the port number and token there.
1. Set up an SSH tunnel and connect (From your **local machine**).
2. You'll be prompted to copy/paste a token from the terminal to the browser.
3. Finally, create a notebook named `p8.ipynb` inside of `src/` in your project repo. You'll answer 10 questions in the notebook.

### VM Questions
The following questions will help you check that you created your GCP VM correctly.

#### Q1: What is the OS release?

Write some Python code in a cell starting with `#q1` that reads `/etc/os-release` to a string that is used for the cell output (last line of the cell -- don't use print).

#### Q2: What CPUs does your VM have?

Use the `subprocess` module that comes with Python to programmatically run the `lscpu` program and capture the output in a string that you'll use for the output.

## Part 2: GCS Bucket
Navigate to [Google Cloud Storage WebUI](https://console.cloud.google.com/storage/).  Manually create a private GCS bucket. Bucket names must be globally unique, so you'll need to think of a name that nobody else in the world has already used. For location, choose Multi-region: `us (multiple regions in the United States)`.

Use [pyarrow](https://arrow.apache.org/docs/python/generated/pyarrow.fs.GcsFileSystem.html) in your Jupyter notebook to connect to your bucket.  Read the bytes from the local `wi-schools-raw.parquet` file and use pyarrow to write it to a new GCS file in your bucket.

### Handling Bucket Names in a Team

Since bucket names are globally unique, if you are working in pairs, each partner has their own GCP project and bucket.  
This means you **cannot** hard-code the same bucket name and expect the same code to work for both partners.
The strategies below can also apply to other variables, not just the bucket.
Below are two recommended solutions  *(not graded, but good practice)*:
#### Option A — Environment Variable for Bucket Name
At the top of your `p8.ipynb`:

```python
import os
P8_BUCKET = os.environ["P8_BUCKET"]
```
Use P8_BUCKET everywhere in your code.

Each partner configures their own environment variable once:
```bash
export P8_BUCKET=your-bucket-name
```
Same pattern as earlier projects where we set: export PROJECT=p7

#### Option B — Config File
Create a file named p8_config.json (do not push this to gitlab):
```JSON
{
  "bucket": "your-bucket-name"
}
```
Load it at the top of your notebook:
```python
import json
with open("p8_config.json") as f:
    config = json.load(f)

P8_BUCKET = config["bucket"]
```
Both approaches avoid bucket naming conflicts and improve notebook portability.

---

#### Q3: What are the paths of all the files/directories in the top-level of your bucket?

Return your answer as a list.

#### Q4: What is the modification time of wi-schools-raw.parquet, in nanoseconds?
Return your answer as an int.

## Part 3: Dataform
You'll use Dataform to create a pipeline that brings data from your GCS bucket into a BigQuery dataset.  Create a private BigQuery dataset named `p8` within your project.  You can decide to do this manually via the cloud console or programmatically using a BigQuery client in your notebook.  The dataset should have `US(multiple regions in United States)` as the data location.

### Dataform Setup
Now, let's create a Dataform workspace:

1. Navigate to [BigQuery](https://console.cloud.google.com/bigquery)
2. Click `Dataform` in the menu on the left
3. Click `Create Repository`
4. Choose any Repository ID you like, and select "us-central1" for the Region.
5. Navigate to the newly created repo. Click `Create Development Workspace`. Give it an ID and navigate to it.
6. Click `Initialize Workspace`
7. Navigate to the Workspace and edit the `workflow_settings.yaml` file. 
    - defaultLocation should be "US"
    - defaultDataset should be "p8".

### Pipeline Code
Now, create 3 `.sqlx` files on your VM defining Dataform actions:
* **wi_counties.sqlx**: select from `bigquery-public-data.geo_us_boundaries.counties` to materialize a table of counties within Wisconsin (you can hardcode the FIPS code of 55 for Wisconsin). Set the config name to wi_counties.
* **schools.sqlx**: use a `LOAD DATA OVERWRITE...` query to create a table `<YOUR_PROJECT>.p8.schools` from the `wi-schools-raw.parquet` file in your GCS bucket.  The config should specify `type: "operations"` and `hasOutput: true` because the SQL doesn't return results, so Dataform cannot infer these details. Set the config name to schools.
* **wi_county_schools.sqlx**: this should geographically join schools to counties to produce a table with (a) all the columns of schools, (b) a `location` column which is an `ST_GEOGPOINT` based on coordinates of the school, and (c) a `county_name` column indicating the county in which the school is located.  This should use Dataform references to the other tables (`wi_counties` and `schools`), like `${ref('INPUT_TABLE')}`. Set the config name to wi_county_schools.


Your notebook should contain code that uses a
`dataform.DataformClient` to call `.write_file(...)` to upload each of these to the workspace that you created manually (make sure they were uploaded to the definitions folder). Your code should also call `create_compilation_result` to compile your sqlx files.  Here is an example of how to make the call:

```python
compilation = dfm.create_compilation_result(dataform.CreateCompilationResultRequest(
    parent="projects/????/locations/us-central1/repositories/????",
    compilation_result=dataform.CompilationResult(
        workspace="projects/????/locations/us-central1/repositories/????/workspaces/????",
    ),
))
assert compilation.compilation_errors == []
```

If all `.sqlx` files compile successfully, you should see them in the Dataform web UI, and the Compiled graph (which you can view for Dataform in the cloud console) should look like this:

![compiled-graph.jpg](compiled-graph.jpg)

Then execute the actions from the Dataform UI, just like we did in class, choosing "Execute with user credentials of <your email>".  Since you own your GCP project, your account already has the BigQuery and GCS permissions the pipeline needs.

#### Q5: What are the dependencies between all the Dataform tables?

Return your answer as a dictionary, where each key is an action, and the value is a list of dependencies for that action.  It should look like the following (possibly with additional entries if you have created other actions for practice):

```
{'schools': [],
 'wi_counties': [],
 'wi_county_schools': ['schools', 'wi_counties'],
 ...
}
```

**Hint:** your previous `create_compilation_result` should have
  returned a response object from which you can extract a compilation
  name: `.name`.  You can use this to lookup details about the
  pipeline in the compilation results:

```python
response = dfm.query_compilation_result_actions(
    request={"name": compilation_result_name}
)
```

You can loop over `response.compilation_result_actions`.  Each `action` will have an `action.target.name` and `action.relation.dependency_targets`.

## Part 4: BigQuery

#### Q6: How many counties are in Wisconsin?

Query your new `wi_counties` table to calculate the answer. Do your query in your notebook, using either Jupyter magic (`%%bigquery`) or pure Python (`bq.query(...)` where `bq` is a `bigquery.Client`).
Return your answer as an int.

#### Q7: How many public schools are there in Wisconsin?

Use your `wi_county_schools` table. Count schools where the agency type is "Public school" exactly. Return your answer as an int.

#### Q8: Which counties have at least 2 cities that each contain 3 or more public high schools?

Use the `.query()` method for this question.
Write your query using the [pipe query syntax](https://docs.cloud.google.com/bigquery/docs/reference/standard-sql/pipe-syntax) we covered in class. If you prefer, you may first write the query in standard SQL and then translate it into pipe syntax; notice how the structure and readability change. But you will only be graded on the pipe-syntax query and the final result.

Return your answer as a list, e.g.:
```
['Brown', 'Dane', ...]
```

#### Q9: How many times can you run the query from Q8 before you exhaust the BigQuery free tier (1 TiB of processed data)?

Return your answer as an int, rounding down.

#### Q10: Which MMSD elementary schools are named after people/places/etc?

Filter the schools as follows:
 - district: "Madison Metropolitan"
 - agency_type: "Public school"
 - school_type: "Elementary School"

You will now classify them, similar to the following:
- **Person** — e.g., `Franklin Elementary`
- **Place** — e.g., `Southside Elementary School`
- **Other** — e.g., `Nuestro Mundo`

Read about BigQuery’s `AI.CLASSIFY` function: https://docs.cloud.google.com/bigquery/docs/reference/standard-sql/bigqueryml-syntax-ai-classify#syntax.  Make sure the Agent Platform API is enabled: https://console.cloud.google.com/apis/library/aiplatform.googleapis.com.

Remove the words "Elementary" and "School" from names before classifying.

Your results should be in a dictionary, similar to the following (some classifications may vary):

```
{'4K PK Off Site': 'Other',
 'Cesar Chavez Elementary': 'Person',
 'Crestwood Elementary': 'Place',
 'Dr Virginia Henderson Elementary School': 'Person',
 'Elvehjem Elementary': 'Person',
 'Emerson Elementary': 'Person',
 'Franklin Elementary': 'Person',
 'Gompers Elementary': 'Person',
 'Hawthorne Elementary': 'Person',
 'Huegel Elementary': 'Other',
 'Kennedy Elementary': 'Person',
 'Lake View Elementary': 'Place',
 'Lapham Elementary': 'Person',
 'Leopold Elementary': 'Person',
 'Lincoln Elementary': 'Person',
 'Lindbergh Elementary': 'Person',
 'Lowell Elementary': 'Place',
 'Marquette Elementary': 'Other',
 'Mendota Elementary': 'Place',
 'Midvale Elementary': 'Place',
 'Milele Chikasa Anana Elementary School': 'Person',
 'Muir Elementary': 'Person',
 'Nuestro Mundo': 'Other',
 'Olson Elementary': 'Person',
 'Orchard Ridge Elementary': 'Place',
 'Randall Elementary School': 'Person',
 'Sandburg Elementary': 'Person',
 'Schenk Elementary': 'Person',
 'Shorewood Hills Elementary': 'Place',
 'Southside Elementary School': 'Place',
 'Stephens Elementary': 'Person',
 'Thoreau Elementary': 'Person',
 'Van Hise Elementary': 'Person'}
```

## Submission

When you are all done, commit and push to GitLab.

Verify that your submission repository has the following structure with at least these files committed:

```
<your p8 repository>
└── src
    ├── definitions
    │   ├── wi_counties.sqlx
    │   ├── schools.sqlx
    │   └── wi_county_schools.sqlx
    └── p8.ipynb
```

Do not forget to revoke the permission to access your cloud account:

```
gcloud auth application-default revoke
```

## Testing

The P8 tester is available as of **2026-12-03** in **autobadger 2.5.5**.

With your `venv` active, install or update `autobadger` from the official repository:

```bash
python3 -m pip install --upgrade "git+https://git.doit.wisc.edu/cdis/cs/courses/cs544/tools/autobadger.git@master"
autobadger --info
```

Check that `autobadger --info` reports version **2.5.5** or newer.

Run every cell in `src/p8.ipynb` and save the notebook with its outputs before
running the tester. The P8 grader reads the saved notebook outputs and your
`.sqlx` files; it does not call Google Cloud. From your P8 project directory, run:

```bash
autobadger --project p8 --verbose
```
