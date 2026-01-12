# Exam Prepper Crawler

A Python crawler to scrape certification questions from ExamPrepper and generate a well-organized PDF document.

## Features

- 🌐 Uses Brave browser with your existing session (no need to login)
- 📝 Scrapes all questions and answer options
- 📄 Generates a professionally formatted PDF
- 💾 Creates JSON backup of all questions
- 🔄 Handles pagination automatically (clicks Next twice per question)
- 🛡️ Robust error handling and retry logic

## Prerequisites

1. **Brave Browser** installed
2. **Python 3.8+** installed
3. **ChromeDriver** (or use webdriver-manager)

## Installation

1. Install the required Python packages:

```bash
pip install -r requirements.txt
```

Or install manually:

```bash
pip install selenium reportlab webdriver-manager
```

## Usage

### Important: Before Running

**⚠️ Close ALL Brave browser windows!** The script needs to use your Brave profile, which requires exclusive access.

### Running the Crawler

```bash
python exam_crawler.py
```

### What Happens

1. The script opens Brave with your existing profile (keeping your login session)
2. Navigates to the exam URL
3. Waits 5 seconds for you to verify you're on the right page
4. Starts scraping questions:
   - Reads the current question and options
   - Clicks "Next" to see the answer explanation
   - Clicks "Next" again to move to the next question
   - Repeats until all questions are scraped
5. Generates two output files:
   - `certification_exam_questions.pdf` - Nicely formatted PDF
   - `certification_exam_questions.json` - JSON backup

## Configuration

You can modify these settings in the `main()` function:

```python
EXAM_URL = "https://www.examprepper.co/exam?id=njuINSsk74CS9paSWEQG"
OUTPUT_PDF = "certification_exam_questions.pdf"
OUTPUT_JSON = "certification_exam_questions.json"
MAX_QUESTIONS = None  # Set to a number to limit (e.g., 10), or None for all
```

## Troubleshooting

### "Browser won't start"
- Make sure all Brave windows are closed
- Check that Brave is installed in the default location
- Try installing webdriver-manager: `pip install webdriver-manager`

### "Can't find questions"
- The page structure might be different
- Check the browser window to see what's being displayed
- You may need to adjust the CSS selectors in `scrape_question()`

### "Session not logged in"
- Make sure you're logged into ExamPrepper in your default Brave profile
- Try opening Brave manually, logging in, then closing it before running the script

## Output Format

The PDF includes:
- **Title page** with metadata (total questions, generation date)
- **Each question** with:
  - Question number
  - Question text
  - Multiple choice options (A, B, C, D, etc.)
- **Clean formatting** with proper spacing and page breaks

## Advanced Usage

### Using a Specific Brave Profile

```python
crawler = ExamCrawler(brave_profile_path="C:\\Path\\To\\Your\\Profile")
```

### Limiting Questions (for testing)

```python
crawler.crawl_all_questions(max_questions=10)
```

### Customizing PDF Output

Edit the `generate_pdf()` method to customize:
- Colors
- Font sizes
- Spacing
- Page layout

## File Structure

```
crawler/
├── exam_crawler.py       # Main crawler script
├── requirements.txt      # Python dependencies
├── README.md            # This file
├── certification_exam_questions.pdf   # Generated PDF (after running)
└── certification_exam_questions.json  # JSON backup (after running)
```

## Notes

- The crawler waits 2 seconds between page transitions for stability
- It detects duplicate questions to know when it's reached the end
- All questions are backed up in JSON format
- The PDF is formatted for easy printing and reading

## Support

If you encounter issues:
1. Check that Brave browser is properly installed
2. Verify you're logged into ExamPrepper
3. Try adjusting the `time.sleep()` values if pages load slowly
4. Check the console output for specific error messages
