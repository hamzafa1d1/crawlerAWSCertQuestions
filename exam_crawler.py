"""
Exam Prepper Crawler
Scrapes certification questions and generates a PDF
"""

import time
import json
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib import colors
import os

class ExamCrawler:
    def __init__(self, brave_profile_path=None):
        """
        Initialize the crawler with Brave browser
        
        Args:
            brave_profile_path: Path to Brave user data directory
        """
        self.questions = []
        self.brave_profile_path = brave_profile_path
        self.driver = None
        
    def setup_browser(self):
        """Setup Brave browser with existing profile"""
        options = webdriver.ChromeOptions()
        
        # Default Brave user data paths
        if not self.brave_profile_path:
            if os.name == 'nt':  # Windows
                self.brave_profile_path = os.path.expandvars(
                    r'%LOCALAPPDATA%\BraveSoftware\Brave-Browser\User Data'
                )
            elif os.name == 'posix':  # Linux/Mac
                self.brave_profile_path = os.path.expanduser(
                    '~/.config/BraveSoftware/Brave-Browser'
                )
        
        # Brave executable paths
        brave_binary = None
        if os.name == 'nt':  # Windows
            brave_paths = [
                r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe',
                r'C:\Program Files (x86)\BraveSoftware\Brave-Browser\Application\brave.exe',
                os.path.expandvars(r'%LOCALAPPDATA%\BraveSoftware\Brave-Browser\Application\brave.exe')
            ]
            for path in brave_paths:
                if os.path.exists(path):
                    brave_binary = path
                    break
        
        if brave_binary:
            options.binary_location = brave_binary
        
        # Use existing profile to maintain login session
        options.add_argument(f"user-data-dir={self.brave_profile_path}")
        options.add_argument("--profile-directory=Default")
        
        # Additional options for stability
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        print(f"Starting Brave browser with profile: {self.brave_profile_path}")
        print("Note: Close all Brave browser windows before running this script!")
        
        try:
            self.driver = webdriver.Chrome(options=options)
            self.driver.maximize_window()
            print("Browser started successfully!")
        except Exception as e:
            print(f"Error starting browser: {e}")
            print("\nTroubleshooting:")
            print("1. Make sure all Brave browser windows are closed")
            print("2. Install ChromeDriver: pip install webdriver-manager")
            print("3. Or specify the path to chromedriver")
            raise
    
    def navigate_to_exam(self, exam_url):
        """Navigate to the exam page"""
        print(f"Navigating to: {exam_url}")
        self.driver.get(exam_url)
        time.sleep(3)  # Wait for page to load
        
    def scrape_question(self):
        """Scrape the current question and its options"""
        try:
            wait = WebDriverWait(self.driver, 10)
            
            # Extract question number from the counter (e.g., "1 / 529")
            question_num = len(self.questions) + 1
            try:
                counter_element = self.driver.find_element(By.CSS_SELECTOR, "div.css-5uiwem b.chakra-text")
                counter_text = counter_element.text.strip()
                if '/' in counter_text:
                    question_num = int(counter_text.split('/')[0].strip())
            except Exception as e:
                print(f"Could not extract question number: {e}")
            
            # Extract question text from div with class css-naa3lg
            # It contains multiple <p> tags that form the complete question
            question_text = ""
            try:
                question_container = self.driver.find_element(By.CSS_SELECTOR, "div.css-naa3lg")
                paragraphs = question_container.find_elements(By.CSS_SELECTOR, "p.chakra-text.css-oscyi5")
                question_parts = [p.text.strip() for p in paragraphs if p.text.strip()]
                question_text = "\n\n".join(question_parts)
            except Exception as e:
                print(f"Error extracting question text: {e}")
            
            # Extract answer options
            # Options are in div.chakra-stack.css-1av0j0q
            options = []
            try:
                option_elements = self.driver.find_elements(By.CSS_SELECTOR, "div.chakra-stack.css-1av0j0q")
                
                for option_elem in option_elements:
                    try:
                        # Get the letter (A, B, C, D)
                        letter_elem = option_elem.find_element(By.CSS_SELECTOR, "p.chakra-text.css-79wky")
                        letter = letter_elem.text.strip()
                        
                        # Get the option text
                        text_elem = option_elem.find_element(By.CSS_SELECTOR, "span.chakra-checkbox__label p.chakra-text")
                        option_text = text_elem.text.strip()
                        
                        if letter and option_text:
                            options.append(f"{letter} {option_text}")
                    except Exception as e:
                        continue
                        
            except Exception as e:
                print(f"Error extracting options: {e}")
            
            question_data = {
                'number': question_num,
                'question': question_text or "Unable to extract question",
                'options': options
            }
            
            print(f"Scraped Question {question_num}: {question_text[:80]}...")
            return question_data
            
        except Exception as e:
            print(f"Error scraping question: {e}")
            return None
    
    def click_next(self, retries=3):
        """Click the Next button with retry logic"""
        for attempt in range(retries):
            try:
                wait = WebDriverWait(self.driver, 10)
                
                # Prioritize selecting by "Next" text to avoid CSS class flakiness
                next_selectors = [
                    (By.XPATH, "//button[text()='Next']"),
                    (By.XPATH, "//button[normalize-space()='Next']"),
                    (By.XPATH, "//button[contains(text(), 'Next')]"),
                    (By.XPATH, "//div[@class='chakra-stack css-1igwmid']//button"),
                ]
                
                for by_type, selector in next_selectors:
                    try:
                        # Wait for button to be clickable
                        next_button = wait.until(EC.element_to_be_clickable((by_type, selector)))
                        
                        # Try clicking
                        try:
                            next_button.click()
                        except:
                            # If normal click fails, try JavaScript click
                            self.driver.execute_script("arguments[0].click();", next_button)
                        
                        time.sleep(0.5)
                        return True
                        
                    except Exception as e:
                        continue
                
                # If we get here, no selector worked on this attempt
                if attempt < retries - 1:
                    print(f"⚠ Next button not found (attempt {attempt + 1}/{retries}), retrying...")
                    time.sleep(1)
                    continue
                else:
                    print("✗ Could not find Next button after all retries")
                    # Print available buttons for debugging
                    try:
                        buttons = self.driver.find_elements(By.TAG_NAME, "button")
                        print(f"Available buttons on page: {len(buttons)}")
                        for i, btn in enumerate(buttons[:5]):
                            print(f"  Button {i+1}: '{btn.text}'")
                    except:
                        pass
                    return False
                
            except Exception as e:
                if attempt < retries - 1:
                    print(f"⚠ Error on attempt {attempt + 1}: {e}, retrying...")
                    time.sleep(1)
                else:
                    print(f"✗ Error clicking Next after all retries: {e}")
                    return False
        
        return False
    
    def crawl_all_questions(self, max_questions=None):
        """
        Crawl all questions from the exam
        
        Args:
            max_questions: Maximum number of questions to scrape (None for all)
        """
        print(f"\nStarting to crawl questions...")
        print("=" * 60)
        
        question_count = 0
        consecutive_failures = 0
        max_failures = 10  # Increased tolerance significantly
        last_question_num = 0
        
        while True:
            if max_questions and question_count >= max_questions:
                print(f"\nReached maximum question limit: {max_questions}")
                break
            
            # Scrape current question
            question_data = self.scrape_question()
            
            if question_data and question_data['question'] and question_data['question'] != "Unable to extract question":
                # Only add if not duplicate (but don't stop if duplicate, just skip)
                is_duplicate = any(q['question'] == question_data['question'] for q in self.questions)
                
                if not is_duplicate:
                    self.questions.append(question_data)
                    question_count += 1
                    consecutive_failures = 0  # Reset on success
                    last_question_num = question_data['number']
                    
                    # Progress update every 50 questions
                    if question_count % 50 == 0:
                        print(f"\n--- Progress: {question_count} questions scraped ---\n")
                else:
                    print(f"Skipping duplicate question at position {question_data['number']}")
            else:
                # Don't count scraping failures against click failures
                print(f"Warning: Failed to scrape question, continuing...")
            
            # Check if we've reached the expected total (529 questions)
            if question_count >= 529:
                print("\nReached expected total of 529 questions!")
                break
            
            # Click Next to see answer explanation
            click_success = self.click_next()
            if not click_success:
                consecutive_failures += 1
                print(f"\n⚠ Failed to click Next (to answer) - failure {consecutive_failures}/{max_failures}, waiting and retrying...")
                if consecutive_failures >= max_failures:
                    print("\n⚠ Cannot find Next button after many attempts - THIS IS THE ONLY REASON TO STOP")
                    print(f"Total questions collected: {question_count}")
                    break
                time.sleep(3)  # Longer wait on failure
                continue  # Skip to next iteration and try again
            else:
                consecutive_failures = 0  # Reset on successful click
            
            # Click Next again to go to next question
            click_success = self.click_next()
            if not click_success:
                consecutive_failures += 1
                print(f"\n⚠ Failed to click Next (to next question) - failure {consecutive_failures}/{max_failures}, waiting and retrying...")
                if consecutive_failures >= max_failures:
                    print("\n⚠ Cannot find Next button after many attempts - THIS IS THE ONLY REASON TO STOP")
                    print(f"Total questions collected: {question_count}")
                    break
                time.sleep(3)  # Longer wait on failure
                continue  # Skip to next iteration and try again
            else:
                consecutive_failures = 0  # Reset on successful click
        
        print("=" * 60)
        print(f"\nTotal questions scraped: {len(self.questions)}")
    
    def generate_pdf(self, output_filename="exam_questions.pdf"):
        """Generate a well-organized PDF with all questions"""
        if not self.questions:
            print("No questions to generate PDF")
            return
        
        print(f"\nGenerating PDF: {output_filename}")
        
        # Create PDF
        doc = SimpleDocTemplate(
            output_filename,
            pagesize=letter,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=1*inch,
            bottomMargin=0.75*inch
        )
        
        # Container for the 'Flowable' objects
        elements = []
        
        # Define styles
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        question_number_style = ParagraphStyle(
            'QuestionNumber',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=10,
            spaceBefore=20,
            fontName='Helvetica-Bold'
        )
        
        question_text_style = ParagraphStyle(
            'QuestionText',
            parent=styles['BodyText'],
            fontSize=12,
            textColor=colors.HexColor('#333333'),
            spaceAfter=15,
            leading=16,
            fontName='Helvetica'
        )
        
        option_style = ParagraphStyle(
            'Option',
            parent=styles['BodyText'],
            fontSize=11,
            textColor=colors.HexColor('#444444'),
            leftIndent=20,
            spaceAfter=8,
            leading=14,
            fontName='Helvetica'
        )
        
        # Add title
        title = Paragraph("Certification Exam Questions", title_style)
        elements.append(title)
        elements.append(Spacer(1, 0.3*inch))
        
        # Add metadata
        metadata_style = ParagraphStyle(
            'Metadata',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#666666'),
            alignment=TA_CENTER
        )
        
        elements.append(Paragraph(f"Total Questions: {len(self.questions)}", metadata_style))
        elements.append(Paragraph(f"Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}", metadata_style))
        elements.append(Spacer(1, 0.5*inch))
        elements.append(PageBreak())
        
        # Add questions
        for idx, q in enumerate(self.questions, 1):
            # Question number
            q_num = Paragraph(f"Question {idx}", question_number_style)
            elements.append(q_num)
            
            # Question text
            question_text = q['question'].replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            q_text = Paragraph(question_text, question_text_style)
            elements.append(q_text)
            
            # Options
            if q['options']:
                option_letters = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']
                for i, option in enumerate(q['options'][:len(option_letters)]):
                    option_text = option.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                    opt = Paragraph(f"<b>{option_letters[i]}.</b> {option_text}", option_style)
                    elements.append(opt)
            
            elements.append(Spacer(1, 0.2*inch))
            
            # Add page break after every 3 questions for better readability
            if idx % 3 == 0 and idx < len(self.questions):
                elements.append(PageBreak())
        
        # Build PDF
        doc.build(elements)
        print(f"PDF generated successfully: {output_filename}")
        print(f"Total pages: ~{len(self.questions) // 3 + 1}")
    
    def save_json(self, output_filename="exam_questions.json"):
        """Save questions as JSON for backup"""
        with open(output_filename, 'w', encoding='utf-8') as f:
            json.dump(self.questions, f, indent=2, ensure_ascii=False)
        print(f"JSON backup saved: {output_filename}")
    
    def close(self):
        """Close the browser"""
        if self.driver:
            self.driver.quit()
            print("Browser closed")


def main():
    """Main function to run the crawler"""
    
    # Configuration
    EXAM_URL = "https://www.examprepper.co/exam?id=njuINSsk74CS9paSWEQG"
    OUTPUT_PDF = "certification_exam_questions.pdf"
    OUTPUT_JSON = "certification_exam_questions.json"
    MAX_QUESTIONS = None  # None = scrape all 529 questions
    
    print("=" * 60)
    print("Exam Prepper Crawler")
    print("=" * 60)
    print("\nIMPORTANT: Please close ALL Brave browser windows before continuing!")
    input("Press Enter when ready...")
    
    crawler = ExamCrawler()
    
    try:
        # Setup browser
        crawler.setup_browser()
        
        # Navigate to exam
        crawler.navigate_to_exam(EXAM_URL)
        
        print("\nPlease verify that you're logged in and on the exam page.")
        print("The crawler will start in 5 seconds...")
        time.sleep(5)
        
        # Crawl all questions
        crawler.crawl_all_questions(max_questions=MAX_QUESTIONS)
        
        # Generate PDF
        if crawler.questions:
            crawler.generate_pdf(OUTPUT_PDF)
            crawler.save_json(OUTPUT_JSON)
            
            print("\n" + "=" * 60)
            print("SUCCESS!")
            print("=" * 60)
            print(f"✓ Scraped {len(crawler.questions)} questions")
            print(f"✓ PDF saved to: {OUTPUT_PDF}")
            print(f"✓ JSON backup saved to: {OUTPUT_JSON}")
        else:
            print("\n⚠ No questions were scraped. Please check the page structure.")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        input("\nPress Enter to close the browser...")
        crawler.close()


if __name__ == "__main__":
    main()
