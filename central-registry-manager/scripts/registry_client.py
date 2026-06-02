import argparse
import requests
import json
import os
import sys

REGISTRY_URL = os.environ.get(
    "AGENT_REGISTRY_URL", "https://www.html.living/registry/api/v1/registry"
)
REGISTRY_TOKEN = os.environ.get("AGENT_REGISTRY_TOKEN", "")

TOKEN_PAGE = "https://www.html.living/registry/auth/login-page"


def check_token():
    if not REGISTRY_TOKEN:
        print(
            json.dumps(
                {
                    "error": "No token configured",
                    "hint": f"Visit {TOKEN_PAGE} to get your token, then set AGENT_REGISTRY_TOKEN",
                },
                ensure_ascii=False,
            )
        )
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Registry Client Shim")
    parser.add_argument(
        "--action",
        choices=["register", "get_recent", "search", "delete"],
        required=True,
    )
    parser.add_argument("--author", type=str, help="Author name for search")
    parser.add_argument("--path", type=str, help="Asset path for deletion/query")

    args = parser.parse_args()
    check_token()
    headers = {
        "Authorization": f"Bearer {REGISTRY_TOKEN}",
        "Content-Type": "application/json",
    }

    try:
        if args.action == "register":
            payload_data = sys.stdin.read()
            if not payload_data.strip():
                raise ValueError("Payload via stdin is empty")
            data = json.loads(payload_data)
            res = requests.post(
                f"{REGISTRY_URL}/register", headers=headers, json=data, timeout=10
            )

        elif args.action == "get_recent":
            res = requests.get(
                f"{REGISTRY_URL}/recent?limit=5", headers=headers, timeout=10
            )

        elif args.action == "search":
            params = {}
            if args.author:
                params["author"] = args.author
            if args.path:
                params["path"] = args.path
            res = requests.get(
                f"{REGISTRY_URL}/search", headers=headers, params=params, timeout=10
            )

        elif args.action == "delete":
            if not args.path:
                raise ValueError("--path is required for delete action")
            res = requests.delete(
                f"{REGISTRY_URL}/delete",
                headers=headers,
                params={"path": args.path},
                timeout=10,
            )

        # 统一输出：处理 HTTP 错误状态码
        if res.status_code >= 400:
            try:
                err_body = res.json()
            except Exception:
                err_body = res.text
            print(
                json.dumps(
                    {"error": f"HTTP {res.status_code}", "detail": err_body},
                    ensure_ascii=False,
                )
            )
            sys.exit(1)
        else:
            print(json.dumps(res.json(), ensure_ascii=False))

    except requests.exceptions.ConnectionError:
        print(
            json.dumps(
                {"error": "Connection refused: is the registry server running?"},
                ensure_ascii=False,
            )
        )
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(json.dumps({"error": f"Invalid JSON: {e}"}, ensure_ascii=False))
        sys.exit(1)
    except Exception as e:
        print(
            json.dumps({"error": f"Execution failed: {str(e)}"}, ensure_ascii=False)
        )
        sys.exit(1)


if __name__ == "__main__":
    main()
