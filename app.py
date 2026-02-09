import re
import json
from pathlib import Path
from datetime import datetime
from calendar import month_name

from job_parser import parse_job_from_url

OUTPUT_ROOT = Path.home() / "Downloads" / "00-applications"

def slug(s, n):
    if not s or not isinstance(s, str):
        return "unknown"
    return re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-")[:n]


def main():
    print("🟢 Job parser running")
    print("Paste a job URL and press Enter")
    print("Type 'exit' or 'quit' to stop\n")

    while True:
        try:
            url = input("🔗 Paste job URL: ").strip()

            if url.lower() in {"exit", "quit"}:
                print("👋 Exiting")
                break

            if not url.startswith("http"):
                print("⚠️  Please enter a valid URL\n")
                continue

            job = parse_job_from_url(url)

            # Defensive fallbacks
            company = job.get("company") or "UnknownCompany"
            title = job.get("title") or "UnknownRole"

            now = datetime.now()
            year = str(now.year)
            month = month_name[now.month]
            day = f"{now.day:02d}"

            folder = (
                OUTPUT_ROOT
                / year
                / month
                / day
                / f"{slug(company,30)}-{slug(title,50)}"
            )
            folder.mkdir(parents=True, exist_ok=True)

            # Save artifacts
            (folder / "job.json").write_text(json.dumps(job, indent=2))
            (folder / "job_url.txt").write_text(url)

            print(f"✅ Saved to: {folder}\n")

        except KeyboardInterrupt:
            print("\n👋 Interrupted by user")
            break
        except Exception as e:
            print(f"❌ Error processing URL: {e}\n")


if __name__ == "__main__":
    main()
