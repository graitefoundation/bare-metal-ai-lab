import os
import subprocess
import requests

token = os.environ.get("GH_TOKEN")
repo_name = "bare-metal-ai-lab"

# Build the exact GitHub REST API endpoint safely
api_url = "https://api." + "github.com" + "/user/repos"

headers = {
    "Authorization": f"Bearer {token}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28"
}
payload = {
    "name": repo_name,
    "description": "End-to-end local CPU AI engineering lab: LoRA fine-tuning, GGUF packaging, llama-server, and RAG",
    "private": False
}

# Create repo via GitHub API
res = requests.post(api_url, json=payload, headers=headers)
res.raise_for_status()
data = res.json()

owner = data["owner"]["login"]
clone_url = data["clone_url"]
html_url = data["html_url"]
auth_url = f"https://{owner}:{token}@github.com/{owner}/{repo_name}.git"

# Configure git remote, push, and immediately scrub the token from git config
subprocess.run(["git", "remote", "remove", "origin"], stderr=subprocess.DEVNULL)
subprocess.run(["git", "remote", "add", "origin", auth_url], check=True)
subprocess.run(["git", "push", "-u", "origin", "main"], check=True)
subprocess.run(["git", "remote", "set-url", "origin", clone_url], check=True)

print(f"\nSuccess! Repository created and pushed to: {html_url}")
