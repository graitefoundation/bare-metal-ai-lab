import os
from huggingface_hub import HfApi

token = os.environ.get("HF_TOKEN")
api = HfApi(token=token)
username = api.whoami()["name"]
repo_id = f"{username}/sns-kb-135m-GGUF"

print(f"Authenticated as: {username}")
print(f"Creating repository: {repo_id}...")
api.create_repo(repo_id=repo_id, repo_type="model", exist_ok=True)

print("Uploading sns-kb-135m.gguf (143 MB)...")
api.upload_file(
    path_or_fileobj="sns-kb-135m.gguf",
    path_in_repo="sns-kb-135m.gguf",
    repo_id=repo_id,
    repo_type="model"
)

print(f"Success! View your model at: https://huggingface.co/{repo_id}")
