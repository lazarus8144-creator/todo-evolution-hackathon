#!/usr/bin/env python3
"""
Deploy Phase II & III Backend to Hugging Face Spaces.

Usage:
    python deploy_to_hf.py --token YOUR_HF_TOKEN

Or set the HF_TOKEN environment variable:
    export HF_TOKEN=your_token_here
    python deploy_to_hf.py
"""

import os
import sys
import argparse
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(description="Deploy to Hugging Face Spaces")
    parser.add_argument("--token", help="Hugging Face API token")
    args = parser.parse_args()

    # Get token from args or environment
    token = args.token or os.environ.get("HF_TOKEN")

    if not token:
        print("Error: HF token required. Use --token or set HF_TOKEN env var")
        print("Get your token at: https://huggingface.co/settings/tokens")
        sys.exit(1)

    try:
        from huggingface_hub import HfApi, upload_folder
    except ImportError:
        print("Installing huggingface_hub...")
        os.system(f"{sys.executable} -m pip install huggingface_hub -q")
        from huggingface_hub import HfApi, upload_folder

    # Configuration
    SPACE_ID = "Cyberdemon99/todo-backend-api"
    BACKEND_DIR = Path(__file__).parent

    print(f"Deploying to: https://huggingface.co/spaces/{SPACE_ID}")
    print(f"Source: {BACKEND_DIR}")

    api = HfApi(token=token)

    # Files to upload
    files_to_upload = [
        "Dockerfile",
        "requirements.txt",
        "alembic.ini",
    ]

    # Directories to upload
    dirs_to_upload = [
        "src",
        "alembic",
    ]

    print("\nUploading files...")

    # Upload individual files
    for filename in files_to_upload:
        filepath = BACKEND_DIR / filename
        if filepath.exists():
            print(f"  Uploading {filename}...")
            api.upload_file(
                path_or_fileobj=str(filepath),
                path_in_repo=filename,
                repo_id=SPACE_ID,
                repo_type="space",
            )

    # Upload directories
    for dirname in dirs_to_upload:
        dirpath = BACKEND_DIR / dirname
        if dirpath.exists():
            print(f"  Uploading {dirname}/...")
            api.upload_folder(
                folder_path=str(dirpath),
                path_in_repo=dirname,
                repo_id=SPACE_ID,
                repo_type="space",
            )

    print("\n✅ Deployment complete!")
    print(f"\nSpace URL: https://huggingface.co/spaces/{SPACE_ID}")
    print(f"API URL: https://cyberdemon99-todo-backend-api.hf.space")
    print("\n⚠️  Don't forget to set GROQ_API_KEY in Space settings!")
    print("   https://huggingface.co/spaces/Cyberdemon99/todo-backend-api/settings")

if __name__ == "__main__":
    main()
