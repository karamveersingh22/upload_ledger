# Project Context Hand‑off Document

## Overview
`upload.py` is a **command‑line utility** that uploads **MAS (Master) JSON data** and/or **LGR (Ledger) JSON data** to a Ledger web application via its REST API. It handles authentication, session verification, and safe JSON payload transmission, providing clear console feedback.

---

## End‑to‑End Flow
1. **Argument Parsing** – The script parses required arguments (`--url`, `--username`, `--password`) and optional file paths (`--mas`, `--lgr`).
2. **Login** – A `POST` request to `<base_url>/api/login` creates a session cookie (`token`).
3. **Session Verification** – A `GET` request to `<base_url>/api/me` confirms the session is valid.
4. **Upload MAS (optional)** –
   - Reads the supplied MAS JSON file.
   - `POST` to `<base_url>/api/` replaces all existing MAS data for the account.
5. **Upload LGR (optional)** –
   - Reads the supplied LGR JSON file.
   - `POST` to `<base_url>/api/company` replaces all existing ledger data for the account.
6. **Summary** – Prints a concise success/failure report for each upload.

---

## Usage Example
```bash
python upload.py \
  --url https://gainonweb.vercel.app \
  --username alice \
  --password supersecret \
  --mas C:\\data\\mas.json \
  --lgr C:\\data\\lgr.json
```
*You must provide at least one of `--mas` or `--lgr`.*

---

## Design Decisions
- **Requests library** – chosen for its simplicity and built‑in session handling.
- **Explicit console UI** – uses `print_step`, `print_ok`, and `print_err` helpers for a clear, colored‑style output.
- **Safety checks** – JSON files are validated before upload; payload size errors (`413`) and auth errors (`401`) are reported with helpful hints.
- **Modular functions** – each logical step (login, verify, upload) is isolated for easier testing and future extension.

---

## Extending the Script
- Add support for additional endpoints by copying the pattern used in `upload_mas`/`upload_lgr`.
- Introduce retry logic (e.g., `tenacity`) for transient network failures.
- Replace console prints with a proper logging framework for production use.

---

## Dependencies
- Python 3.7+
- `requests` – install via `pip install requests`

---

## Known Limitations
- No parallel uploads – MAS and LGR are processed sequentially.
- No built‑in validation of JSON schema – the server is expected to reject malformed payloads.
- Limited to the specific API contract of the Ledger app.

---

## Standalone Executable (.exe)

- **Why**: Allows the uploader to run on any Windows computer without needing a Python runtime.
- **How**: Use *PyInstaller* to bundle the script and its dependencies into a single `.exe` file.
  ```bash
  pip install pyinstaller
  pyinstaller --onefile upload.py
  ```
  The command creates `dist/upload.exe`.
- **Features**:
  - Includes the `requests` library and all required modules.
  - No external Python installation needed on target machines.
  - Works on Windows 7+ (64‑bit) and newer.
- **Running**: The executable accepts the same command‑line arguments as the original script:
  ```bash
  upload.exe --url https://gainonweb.vercel.app \
    --username alice --password secret \
    --mas C:\\data\\mas.json \
    --lgr C:\\data\\lgr.json
  ```
- **Distribution**: The generated `upload.exe` can be placed on a USB drive, shared via network, or bundled with an installer.

---

---

*Prepared for hand‑off to maintainers or new contributors.*
