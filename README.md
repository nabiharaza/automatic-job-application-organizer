# Job Application Organizer

A command-line tool that automatically parses job postings from URLs and organizes them into a structured folder system. Perfect for tracking job applications during your job search.

## ✨ Features

- **Smart Job Parsing**: Extracts company name, job title, responsibilities, requirements, and preferred qualifications
- **Multi-Platform Support**: Works with major job boards including:
  - Greenhouse (direct and embedded)
  - Lever
  - Workday
  - LinkedIn
  - Company career pages
- **Automatic Organization**: Creates a date-based folder structure for easy tracking
- **JSON Export**: Saves structured job data for further processing
- **Iframe Support**: Handles embedded job postings (e.g., Greenhouse embeds on company sites)

## 📁 Folder Structure

Jobs are automatically organized in your Downloads folder:

```
~/Downloads/00-applications/
└── 2026/
    └── February/
        └── 09/
            ├── Google-Senior-Software-Engineer/
            │   ├── job.json
            │   └── job_url.txt
            └── Meta-Product-Manager/
                ├── job.json
                └── job_url.txt
```

## 🚀 Installation

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)

### Step 1: Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/job-application-organizer.git
cd job-application-organizer
```

### Step 2: Create Virtual Environment (Recommended)

```bash
python3 -m venv venv
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate     # On Windows
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Install Playwright Browsers

```bash
playwright install chromium
```

## 📖 Usage

### Basic Usage

Run the application:

```bash
python app.py
```

Then paste any job URL when prompted:

```
🟢 Job parser running
Paste a job URL and press Enter
Type 'exit' or 'quit' to stop

🔗 Paste job URL: https://job-boards.greenhouse.io/stripe/jobs/6543210
✅ Saved to: /Users/you/Downloads/00-applications/2026/February/09/Stripe-Software-Engineer

🔗 Paste job URL: exit
👋 Exiting
```

### Example URLs That Work

```bash
# Greenhouse Direct
https://job-boards.greenhouse.io/gomotive/jobs/8371597002

# Greenhouse Embedded (on company site)
https://coreweave.com/careers/job?4652240006&board=coreweave&gh_jid=4652240006

# Lever
https://jobs.lever.co/company/job-id

# Company Career Pages
https://careers.google.com/jobs/results/123456789
```

### Output Format

Each job is saved as a `job.json` file with the following structure:

```json
{
  "company": "Stripe",
  "title": "Software Engineer",
  "url": "https://job-boards.greenhouse.io/stripe/jobs/6543210",
  "raw_text": "Full job posting text...",
  "responsibilities": [
    "Design and build scalable systems",
    "Collaborate with cross-functional teams"
  ],
  "required": [
    "5+ years of software engineering experience",
    "Proficiency in Python or Go"
  ],
  "preferred": [
    "Experience with distributed systems",
    "Familiarity with payment systems"
  ]
}
```

## 🔧 Configuration

### Change Output Directory

Edit `app.py` to change where jobs are saved:

```python
OUTPUT_ROOT = Path.home() / "Downloads" / "00-applications"  # Default
# Change to:
OUTPUT_ROOT = Path.home() / "Documents" / "JobSearch"
```

## 🛠️ Project Structure

```
job-application-organizer/
├── app.py              # Main CLI application
├── job_parser.py       # Job parsing logic
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## 🐛 Troubleshooting

### "Unknown" Company or Title

Some job pages use JavaScript heavily or have non-standard HTML. The parser will:
1. Try structured data (JSON-LD)
2. Fall back to HTML parsing
3. Extract from URL patterns
4. Use "Unknown" as last resort

### Timeout Errors

If you get timeout errors, the page might be slow to load. The parser waits up to 60 seconds by default.

### Playwright Browser Issues

If Playwright fails, try reinstalling browsers:

```bash
playwright install --force chromium
```

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Add support for new job boards
- Improve parsing accuracy
- Add new features

## 📄 License

MIT License - feel free to use this for your job search!

## 🙏 Acknowledgments

Built with:
- [Playwright](https://playwright.dev/) - Browser automation
- [BeautifulSoup4](https://www.crummy.com/software/BeautifulSoup/) - HTML parsing

