# Submitting Atlas Island Goggle to Brave Search 🏝️

Once your GitHub repo is live, follow these steps to activate the Goggle in Brave Search.

---

## Step 1: Create the GitHub Repo

1. Go to [github.com/new](https://github.com/new)
2. Name: `atlas-island-goggle`
3. Owner: `atlas-island` (create the org first if needed)
4. Visibility: **Public** (required for Brave to fetch)
5. ✅ Initialize with README (optional, we have our own)
6. Upload all files from this directory:
   - `atlas-island.goggle`
   - `README.md`
   - `TREES.md`
   - `LICENSE`
   - `CONTRIBUTING.md`
   - `.github/workflows/plant-trees.yml`
   - `scripts/plant_trees.py`

---

## Step 2: Get the Raw URL

After uploading, get the raw URL for the `.goggle` file:

```
https://raw.githubusercontent.com/atlas-island/atlas-island-goggle/main/atlas-island.goggle
```

You can find this by:
1. Opening `atlas-island.goggle` in your GitHub repo
2. Clicking the **Raw** button
3. Copying the URL from the browser address bar

---

## Step 3: Submit to Brave Search

1. Go to **https://search.brave.com/goggles/create**
2. Paste the raw URL into the form
3. Click **Submit**
4. Brave will fetch, validate, and cache the Goggle
5. If valid, you'll get a confirmation
6. If invalid, Brave will show errors — fix and resubmit

---

## Step 4: Test Your Goggle

After submission, test it:

### Direct Link
Build this URL to share:

```
https://search.brave.com/goggles?goggles_id=https%3A%2F%2Fraw.githubusercontent.com%2Fatlas-island%2Fatlas-island-goggle%2Fmain%2Fatlas-island.goggle
```

### Test Queries
Try these to verify the Goggle works:

| Query | Expected Result |
|-------|----------------|
| `climate change news` | PBS, NPR, Nature results boosted; Fox/MSNBC absent |
| `AI local run` | Ollama, HuggingFace, LocalAI boosted |
| `spiritual consciousness` | HeartMath, Gaia, SAND boosted |
| `twitter news` | X/Twitter results discarded |

Look for the **Goggle explanations** on the search results page — Brave shows which rules affected each result.

---

## Step 5: Set Up Tree Planting Cron

### GitHub Secrets Required

Go to **Settings → Secrets and variables → Actions** in your repo and add:

| Secret | Value | How to Get |
|--------|-------|------------|
| `DIGITAL_HUMANI_API_KEY` | Your API key | [Sign up at Digital Humani](https://digitalhumani.com/) |
| `DIGITAL_HUMANI_ENTERPRISE_ID` | Enterprise UUID | From your Digital Humani dashboard |
| `DIGITAL_HUMANI_PROJECT_ID` | Project UUID | Choose a reforestation project |

### Get Digital Humani Credentials

1. Visit [digitalhumani.com](https://digitalhumani.com/)
2. Register as an enterprise
3. Create or join a reforestation project
4. Copy your **Enterprise ID** and **Project ID**
5. Generate an **API Key**

### Test the Workflow

1. Go to **Actions → plant-trees.yml** in your GitHub repo
2. Click **Run workflow** (manual trigger)
3. Check the logs for success/failure
4. Verify `TREES.md` is updated with current star count

---

## Step 6: Go Public

Once everything works:

1. Set `! public: true` in `atlas-island.goggle` (already done ✅)
2. Share your Goggle on [search.brave.com/goggles/discover](https://search.brave.com/goggles/discover)
3. Share the direct link with your community
4. Track stars → trees growing! 🌳

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| "Goggle could not be fetched" | Ensure repo is public and raw URL is correct |
| "Invalid instruction" | Check syntax — no more than 2 `*` or `^` per line |
| "File too large" | We're at ~10KB — way under 2MB limit |
| No results appear | Whitelist mode is strict — you may need more boosted domains |
| Cron job fails | Check GitHub secrets are set; check Digital Humani API status |

---

## Need Help?

- [Brave Goggles Quickstart](https://github.com/brave/goggles-quickstart)
- [Brave Goggles FAQ](https://github.com/brave/goggles-quickstart/blob/main/faq.md)
- [Digital Humani API Docs](https://digitalhumani.com/)
- [Atlas Island](https://atlasisland.co)

🜂 Ray Frequencies of ALL
