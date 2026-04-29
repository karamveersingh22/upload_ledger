"""
upload.py — CLI uploader for gainonweb.vercel.app (or any deployment)

Usage examples:
  python upload.py --url https://gainonweb.vercel.app --username john --password secret --mas C:\\data\\mas.json --lgr C:\\data\\lgr.json
  python upload.py --url https://gainonweb.vercel.app --username john --password secret --mas C:\\data\\mas.json
  python upload.py --url https://gainonweb.vercel.app --username john --password secret --lgr C:\\data\\lgr.json

Dependencies: Python 3.7+ and 'requests' library.
  Install with: pip install requests
"""

import argparse
import json
import sys

try:
    import requests
except ImportError:
    print("ERROR: 'requests' library not found.")
    print("Install it with:  pip install requests")
    sys.exit(1)


# ─────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────

def print_step(msg: str):
    print(f"\n{'─' * 50}")
    print(f"  {msg}")
    print(f"{'─' * 50}")

def print_ok(msg: str):
    print(f"  ✓  {msg}")

def print_err(msg: str):
    print(f"  ✗  {msg}")

def safe_response_text(resp: "requests.Response") -> str:
    """Return a short, readable snippet of the response body."""
    try:
        body = resp.json()
        return json.dumps(body)
    except Exception:
        text = resp.text.strip()
        return text[:300] if text else "(empty body)"


# ─────────────────────────────────────────────
# Steps
# ─────────────────────────────────────────────

def login(session: "requests.Session", base_url: str, username: str, password: str) -> bool:
    print_step("Step 1 — Login")
    url = f"{base_url}/api/login"
    payload = {"username": username, "password": password}

    try:
        resp = session.post(url, json=payload, timeout=30)
    except requests.exceptions.ConnectionError:
        print_err(f"Cannot reach {url}")
        print_err("Check that --url is correct and the server is running.")
        return False
    except requests.exceptions.Timeout:
        print_err("Login request timed out (30s).")
        return False
    except Exception as e:
        print_err(f"Unexpected error during login: {e}")
        return False

    if resp.status_code == 200:
        # Confirm the cookie was actually set
        if "token" not in session.cookies:
            print_err("Server returned 200 but did NOT set a 'token' cookie.")
            print_err("Double-check the API endpoint or server configuration.")
            return False
        print_ok(f"Login successful (HTTP {resp.status_code}).")
        return True
    else:
        print_err(f"Login failed: {resp.status_code} — {safe_response_text(resp)}")
        if resp.status_code == 401:
            print_err("Hint: Wrong username or password.")
        return False


def verify(session: "requests.Session", base_url: str) -> bool:
    print_step("Step 2 — Verify session")
    url = f"{base_url}/api/me"

    try:
        resp = session.get(url, timeout=30)
    except Exception as e:
        print_err(f"Verify request failed: {e}")
        return False

    if resp.status_code == 200:
        try:
            data = resp.json()
            uname = data.get("username", "unknown")
            role  = data.get("role", "unknown")
            print_ok(f"Logged in as: {uname}  (role: {role})")
        except Exception:
            print_ok("Session is valid (could not parse /api/me body).")
        return True
    else:
        print_err(f"Session verify failed: {resp.status_code} — {safe_response_text(resp)}")
        return False


def load_json_file(path: str) -> "tuple[bool, object]":
    """Returns (success, parsed_json_or_None)."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return True, data
    except FileNotFoundError:
        print_err(f"File not found: {path}")
        return False, None
    except json.JSONDecodeError as e:
        print_err(f"Invalid JSON in file '{path}': {e}")
        return False, None
    except Exception as e:
        print_err(f"Could not read file '{path}': {e}")
        return False, None


def upload_mas(session: "requests.Session", base_url: str, mas_path: str) -> bool:
    print_step("Step 3 — Upload MAS (Master) data")
    print(f"  File: {mas_path}")
    print("  WARNING: This will DELETE all existing MAS data for your account")
    print("           and replace it with the contents of this file.")

    ok, data = load_json_file(mas_path)
    if not ok:
        return False

    url = f"{base_url}/api/"
    try:
        resp = session.post(url, json=data, timeout=60)
    except requests.exceptions.Timeout:
        print_err("MAS upload timed out (60s). The file may be too large.")
        return False
    except Exception as e:
        print_err(f"MAS upload request failed: {e}")
        return False

    if resp.status_code == 200:
        print_ok(f"MAS upload successful — {safe_response_text(resp)}")
        return True
    elif resp.status_code == 401:
        print_err(f"MAS upload failed: 401 Unauthorized — session cookie may have expired.")
        return False
    elif resp.status_code == 413:
        print_err("MAS upload failed: 413 Payload Too Large — JSON file is too big.")
        return False
    else:
        print_err(f"MAS upload failed: {resp.status_code} — {safe_response_text(resp)}")
        return False


def upload_lgr(session: "requests.Session", base_url: str, lgr_path: str) -> bool:
    print_step("Step 3 — Upload LGR (Ledger) data" if True else "Step 4 — Upload LGR (Ledger) data")
    print(f"  File: {lgr_path}")
    print("  WARNING: This will DELETE all existing LGR data for your account")
    print("           and replace it with the contents of this file.")

    ok, data = load_json_file(lgr_path)
    if not ok:
        return False

    url = f"{base_url}/api/company"
    try:
        resp = session.post(url, json=data, timeout=60)
    except requests.exceptions.Timeout:
        print_err("LGR upload timed out (60s). The file may be too large.")
        return False
    except Exception as e:
        print_err(f"LGR upload request failed: {e}")
        return False

    if resp.status_code == 200:
        print_ok(f"LGR upload successful — {safe_response_text(resp)}")
        return True
    elif resp.status_code == 401:
        print_err("LGR upload failed: 401 Unauthorized — session cookie may have expired.")
        return False
    elif resp.status_code == 413:
        print_err("LGR upload failed: 413 Payload Too Large — JSON file is too big.")
        return False
    else:
        print_err(f"LGR upload failed: {resp.status_code} — {safe_response_text(resp)}")
        return False


# ─────────────────────────────────────────────
# Argument parser
# ─────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="upload.py",
        description="Upload MAS and/or LGR JSON files to the Ledger web app via its API.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Upload both files:
    python upload.py --url https://gainonweb.vercel.app --username john --password secret --mas C:\\data\\mas.json --lgr C:\\data\\lgr.json

  Upload only MAS:
    python upload.py --url https://gainonweb.vercel.app --username john --password secret --mas C:\\data\\mas.json

  Upload only LGR:
    python upload.py --url https://gainonweb.vercel.app --username john --password secret --lgr C:\\data\\lgr.json

Common errors:
  401  — Wrong username/password, or session expired.
  413  — JSON file is too large for the server to accept.
  500  — Server-side error; check your JSON format matches what the app expects.
        """
    )

    parser.add_argument(
        "--url",
        required=True,
        help="Base URL of the deployed app (e.g. https://gainonweb.vercel.app)"
    )
    parser.add_argument(
        "--username",
        required=True,
        help="Your login username"
    )
    parser.add_argument(
        "--password",
        required=True,
        help="Your login password"
    )
    parser.add_argument(
        "--mas",
        default=None,
        metavar="PATH",
        help="(Optional) Local path to MAS JSON file (e.g. C:\\data\\mas.json)"
    )
    parser.add_argument(
        "--lgr",
        default=None,
        metavar="PATH",
        help="(Optional) Local path to LGR JSON file (e.g. C:\\data\\lgr.json)"
    )

    return parser


# ─────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────

def main():
    parser = build_parser()
    args = parser.parse_args()

    # Validate: at least one upload target
    if not args.mas and not args.lgr:
        parser.error("You must provide at least one of --mas or --lgr.")

    # Strip trailing slash from URL
    base_url = args.url.rstrip("/")

    print("\n══════════════════════════════════════════════════")
    print("         Ledger CLI Uploader")
    print(f"         Target: {base_url}")
    print("══════════════════════════════════════════════════")

    session = requests.Session()
    results = {}

    # ── 1. Login ──
    if not login(session, base_url, args.username, args.password):
        sys.exit(1)

    # ── 2. Verify ──
    if not verify(session, base_url):
        sys.exit(1)

    # ── 3. Upload MAS ──
    if args.mas:
        results["MAS"] = upload_mas(session, base_url, args.mas)

    # ── 4. Upload LGR ──
    if args.lgr:
        results["LGR"] = upload_lgr(session, base_url, args.lgr)

    # ── Summary ──
    print_step("Summary")
    all_ok = True
    for name, success in results.items():
        if success:
            print_ok(f"{name} upload: SUCCESS")
        else:
            print_err(f"{name} upload: FAILED")
            all_ok = False

    print()
    if all_ok:
        print("  All uploads completed successfully.")
        sys.exit(0)
    else:
        print("  One or more uploads failed. See errors above.")
        sys.exit(1)


if __name__ == "__main__":
    main()