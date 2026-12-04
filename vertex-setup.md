# Setting Up opencode with Gemini via Google Vertex AI

You can use **opencode** with **Gemini 3.8 Flash** through **Google Vertex AI**, billed to the GCP account holding your UW-Madison educational credits (**\$50**). This avoids needing any separate API keys or subscriptions — authentication is handled entirely through `gcloud`.

## Prerequisites

- The Google account you used to redeem your \$50 in educational credits (this may be your **wisc.edu** account or a personal Google account)
- A GCP project (you may already have one; if not, create one at [console.cloud.google.com](https://console.cloud.google.com))

## Step 1: Install the Google Cloud CLI

```bash
sudo snap install google-cloud-cli --classic
```

## Step 2: Log in and set your project

Since you are on a remote machine via SSH, use the `--no-launch-browser` flag:

```bash
gcloud auth login --no-launch-browser
```

This will print a URL — **copy and paste it into a browser on your local machine**, sign in with **the Google account that holds your credits**, then paste the authorization code back into the terminal.

```bash
gcloud config set project YOUR-PROJECT-ID  # e.g., cs544-489719
```

> Find your Project ID at [console.cloud.google.com](https://console.cloud.google.com) in the project selector (top bar).

## Step 3: Enable the Vertex AI API

```bash
gcloud services enable aiplatform.googleapis.com
```

## Step 4: Set up Application Default Credentials

This stores credentials locally so opencode can authenticate with Vertex AI automatically:

```bash
gcloud auth application-default login --no-launch-browser
```

Again, copy the URL to your local browser, sign in with **the same account as in Step 2**, and paste the code back.

## Step 5: Install opencode

```bash
curl -fsSL https://opencode.ai/install | bash
```

The installer adds `opencode` to your `PATH`, but the change only takes effect in a new shell. **Restart your shell** (or just open a new terminal) before continuing.

## Step 6: Set environment variables

Your login from Step 4 tells opencode *who* you are, but not which project to bill or which region to use. There is no way to set these from inside opencode, so they have to come from the environment:

```bash
echo 'export GOOGLE_CLOUD_PROJECT=YOUR-PROJECT-ID' >> ~/.bashrc   # e.g., cs544-489719
echo 'export VERTEX_LOCATION=global' >> ~/.bashrc
```

Restart your shell so the changes take effect.

## Step 7: Run opencode

Navigate to your project directory and launch it, naming the model:

```bash
cd <YOUR PROJECT REPO>
opencode --model google-vertex/gemini-3.8-flash
```

> If you get a "model not found" error, run `/models` inside opencode to list what your project can actually reach, and use the ID you see there.

## Step 8: Set up a billing budget alert (recommended)

To avoid accidentally burning through all \$50 of your credits:

1. Go to [GCP Billing → Budgets & Alerts](https://console.cloud.google.com/billing)
2. Click **"Create Budget"**
3. Set the budget amount to **\$40** with email alerts at 25%, 50%, 80%, and 100%

Gemini 3.8 Flash costs \$0.75 per million input tokens and \$3.75 per million output tokens. You can see your actual spending in the [GCP billing console](https://console.cloud.google.com/billing).
