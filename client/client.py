import argparse
import os
import requests
import sys
import uuid
import tempfile
import shutil
import subprocess
from urllib.parse import urlparse

MCP_SERVER_URL = "http://127.0.0.1:8000"


def is_git_url(value: str) -> bool:
    try:
        parsed = urlparse(value)
        return parsed.scheme in ("http", "https") and parsed.path.endswith(".git") or "github.com" in value
    except Exception:
        return False


def clone_git_repo(repo_url: str) -> str:
    WORKSPACE_ROOT = os.path.expanduser("~/Documents/analyser-mcp/workspaces")
    os.makedirs(WORKSPACE_ROOT, exist_ok=True)

    repo_name = os.path.basename(repo_url).replace(".git", "")
    target_path = os.path.join(WORKSPACE_ROOT, repo_name)

    if os.path.exists(target_path):
        print(f"[!] Repo already exists, reusing: {target_path}")
        return target_path

    print(f"[*] Cloning git repo into {target_path}")

    result = subprocess.run(
        ["git", "clone", "--depth", "1", repo_url, target_path],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        raise RuntimeError(f"Git clone failed:\n{result.stderr}")

    return target_path


def validate_local_path(path: str) -> str:
    abs_path = os.path.abspath(path)
    if not os.path.exists(abs_path):
        raise ValueError(f"Path does not exist: {abs_path}")
    if not os.path.isdir(abs_path):
        raise ValueError("Only directories are supported")
    return abs_path


def main():
    parser = argparse.ArgumentParser(description="MCP Vulnerability Scanner Client")
    parser.add_argument("target", help="Local directory or Git repository URL")
    parser.add_argument("--tool", default="semgrep", choices=["semgrep"])

    args = parser.parse_args()

    temp_git_dir = None

    try:
        # Determine input type
        if is_git_url(args.target):
            source_path = clone_git_repo(args.target)
            temp_git_dir = os.path.dirname(source_path)
        else:
            source_path = validate_local_path(args.target)

        scan_id = str(uuid.uuid4())

        payload = {
            "scan_id": scan_id,
            "tool_name": args.tool,
            "source_path": source_path,
            "options": {}
        }

        print("[*] Sending scan request to MCP Server...")
        resp = requests.post(f"{MCP_SERVER_URL}/scan", json=payload)

        if resp.status_code != 200:
            print("[ERROR] Scan request failed")
            print(resp.text)
            sys.exit(1)

        data = resp.json()

        print("[+] Scan completed")
        print(f"    Scan ID   : {data['scan_id']}")
        print(f"    Tool      : {data['tool_name']}")
        print(f"    Status    : {data['status']}")
        print(f"    Findings  : {data['findings_count']}")
        print(f"    Output    : {data['output_file']}")
        print(f"    Time (s)  : {data['execution_time']}")

    except Exception as e:
        print(f"[ERROR] {e}")
        sys.exit(1)

'''    finally:
        # Cleanup cloned repo
        if temp_git_dir:
            shutil.rmtree(temp_git_dir, ignore_errors=True) '''


if __name__ == "__main__":
    main()
