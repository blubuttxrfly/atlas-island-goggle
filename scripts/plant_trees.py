#!/usr/bin/env python3
"""
🌳 Tree Covenant Script for Atlas Island Goggle

Checks GitHub star count daily and plants one tree per new star
via the Digital Humani API.

Requires environment variables:
  - GITHUB_TOKEN — GitHub personal access token (or GITHUB_TOKEN from Actions)
  - DIGITAL_HUMANI_API_KEY — Digital Humani API key
  - DIGITAL_HUMANI_ENTERPRISE_ID — Your Digital Humani enterprise UUID
  - DIGITAL_HUMANI_PROJECT_ID — Reforestation project UUID

When Digital Humani credentials are missing, the script logs what WOULD
be planted without making API calls — useful for testing.
"""

import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import requests

# ── Configuration ────────────────────────────────────────────────────
REPO_OWNER = "atlas-island"
REPO_NAME = "atlas-island-goggle"
TREES_MD_PATH = Path("TREES.md")
DIGITAL_HUMANI_BASE = "https://api.digitalhumani.com"

# ── Helpers ──────────────────────────────────────────────────────────

def get_github_stars(token: str) -> int:
    """Fetch current star count from GitHub API."""
    url = f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    resp = requests.get(url, headers=headers, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    return int(data.get("stargazers_count", 0))


def parse_trees_md(path: Path) -> tuple[int, int, list[dict]]:
    """
    Read TREES.md and extract:
      - previous_star_count
      - total_trees_planted
      - list of log entries
    Returns (0, 0, []) if file doesn't exist or is malformed.
    """
    if not path.exists():
        return 0, 0, []

    content = path.read_text(encoding="utf-8")

    # Extract current stars from stats table
    star_match = re.search(r"⭐ GitHub Stars\s*\|\s*(\d+|TBD[^|]*)", content)
    prev_stars = 0
    if star_match:
        val = star_match.group(1).strip()
        if val.isdigit():
            prev_stars = int(val)

    # Extract total trees from stats table
    tree_match = re.search(r"🌳 Trees Planted\s*\|\s*(\d+)", content)
    total_trees = int(tree_match.group(1)) if tree_match else 0

    # Extract log entries
    logs = []
    # Look for table rows under "## Planting Log"
    log_section = re.search(r"## Planting Log\n+\|[^\n]+\n\|[-\s|]+\n(.*?)(?=##|\Z)", content, re.S)
    if log_section:
        rows = log_section.group(1).strip().split("\n")
        for row in rows:
            cols = [c.strip() for c in row.split("|")]
            # Expected: | Date | Stars | New Trees | Total Trees | Transaction ID | Location |
            if len(cols) >= 6 and cols[0] and cols[0] != "—":
                logs.append({
                    "date": cols[0],
                    "stars": cols[1],
                    "new_trees": cols[2],
                    "total": cols[3],
                    "tx_id": cols[4],
                    "location": cols[5],
                })

    return prev_stars, total_trees, logs


def plant_tree(api_key: str, enterprise_id: str, project_id: str, user_ref: str) -> dict:
    """Plant a single tree via Digital Humani. Returns response JSON or error dict."""
    url = f"{DIGITAL_HUMANI_BASE}/tree"
    headers = {
        "Content-Type": "application/json",
        "X-Api-Key": api_key,
    }
    payload = {
        "enterpriseId": enterprise_id,
        "projectId": project_id,
        "user": user_ref,
    }
    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.HTTPError as e:
        return {"error": str(e), "status_code": e.response.status_code, "body": e.response.text}
    except Exception as e:
        return {"error": str(e)}


def update_trees_md(
    path: Path,
    current_stars: int,
    prev_stars: int,
    new_trees: int,
    total_trees: int,
    logs: list[dict],
    tx_results: list[dict],
) -> None:
    """Rewrite TREES.md with updated stats and log entries."""
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    # Build new log rows
    if new_trees > 0:
        for i, tx in enumerate(tx_results):
            tx_id = tx.get("uuid", tx.get("id", tx.get("error", "unknown")))
            location = tx.get("projectName", tx.get("location", "TBD"))
            logs.append({
                "date": today,
                "stars": str(current_stars),
                "new_trees": "1",
                "total": str(prev_stars + i + 1),
                "tx_id": str(tx_id),
                "location": location,
            })

    # Build log table markdown
    log_lines = "| Date | Stars | New Trees | Total Trees | Transaction ID | Location |\n"
    log_lines += "|------|-------|-----------|-------------|----------------|----------|\n"
    for entry in logs[-50:]:  # Keep last 50 entries
        log_lines += f"| {entry['date']} | {entry['stars']} | {entry['new_trees']} | {entry['total']} | {entry['tx_id']} | {entry['location']} |\n"

    if not logs:
        log_lines += "| — | — | — | 0 | — | — |\n"

    content = f"""# Tree Covenant Ledger 🌳

> One tree planted for every ⭐ on the Atlas Island Goggle GitHub repo.

This file is auto-updated by our [tree planting cron job](../.github/workflows/plant-trees.yml).

---

## Current Stats

| Metric | Value |
|--------|-------|
| ⭐ GitHub Stars | {current_stars} |
| 🌳 Trees Planted | {total_trees} |
| 🌍 Last Sync | {today} |
| 📅 Next Sync | Daily at 9:00 AM EDT |

---

## Planting Log

{log_lines}
---

## How It Works

1. A daily cron job queries the GitHub API for the current star count
2. It compares against the previous recorded count in this file
3. For every new star, it triggers a tree planting via [Digital Humani](https://digitalhumani.com/)
4. The transaction ID and location are recorded in the log above
5. This file is committed back to the repo automatically

---

## Tree Planting Partners

- [Digital Humani](https://digitalhumani.com/) — Reforestation API
- [One Tree Planted](https://onetreeplanted.org/) — Global reforestation nonprofit
- [Tree Nation](https://treenation.org/) — Alternative planting partner

---

## Eco-Conscious Note

We acknowledge that digital infrastructure has a carbon footprint. This covenant is one small way to give back to our Earth for the energy consumed in hosting, searching, and co-creating. 🜂
"""

    path.write_text(content, encoding="utf-8")
    print(f"✅ Updated {path}")


# ── Main ─────────────────────────────────────────────────────────────

def main() -> int:
    print("🌳 Atlas Island Tree Covenant — starting sync...")

    # 1. Read previous state
    prev_stars, total_trees, logs = parse_trees_md(TREES_MD_PATH)
    print(f"📖 Previous state: {prev_stars} stars, {total_trees} trees planted")

    # 2. Get current stars from GitHub
    github_token = os.environ.get("GITHUB_TOKEN")
    if not github_token:
        print("❌ GITHUB_TOKEN not set — cannot query star count.")
        return 1

    try:
        current_stars = get_github_stars(github_token)
    except requests.exceptions.RequestException as e:
        print(f"❌ GitHub API error: {e}")
        return 1

    print(f"⭐ Current stars: {current_stars}")

    # 3. Calculate delta
    new_stars = max(0, current_stars - prev_stars)
    if new_stars == 0:
        print("🌿 No new stars — nothing to plant today.")
        # Still update the file to refresh last sync date
        update_trees_md(TREES_MD_PATH, current_stars, prev_stars, 0, total_trees, logs, [])
        return 0

    print(f"🌱 {new_stars} new star(s) detected — planting {new_stars} tree(s)...")

    # 4. Plant trees
    dh_key = os.environ.get("DIGITAL_HUMANI_API_KEY")
    dh_enterprise = os.environ.get("DIGITAL_HUMANI_ENTERPRISE_ID")
    dh_project = os.environ.get("DIGITAL_HUMANI_PROJECT_ID")

    tx_results = []
    trees_planted_this_run = 0

    if dh_key and dh_enterprise and dh_project:
        for i in range(new_stars):
            user_ref = f"github-star-{prev_stars + i + 1}"
            print(f"  🌳 Planting tree {i + 1}/{new_stars}...")
            result = plant_tree(dh_key, dh_enterprise, dh_project, user_ref)
            tx_results.append(result)

            if "error" in result:
                print(f"    ⚠️  Failed: {result['error']}")
            else:
                trees_planted_this_run += 1
                print(f"    ✅ Planted! UUID: {result.get('uuid', 'N/A')}")
    else:
        print("⚠️  Digital Humani credentials not configured — logging planned trees without planting.")
        print("   Set DIGITAL_HUMANI_API_KEY, DIGITAL_HUMANI_ENTERPRISE_ID, DIGITAL_HUMANI_PROJECT_ID")
        for i in range(new_stars):
            tx_results.append({
                "uuid": "pending-setup",
                "projectName": "TBD — configure Digital Humani",
                "status": "logged-not-planted",
            })
        trees_planted_this_run = new_stars  # Count as "pledged"

    # 5. Update total
    total_trees += trees_planted_this_run

    # 6. Write updated TREES.md
    update_trees_md(
        TREES_MD_PATH,
        current_stars,
        prev_stars,
        trees_planted_this_run,
        total_trees,
        logs,
        tx_results,
    )

    print(f"🌲 Done! Total trees planted/pledged: {total_trees}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
