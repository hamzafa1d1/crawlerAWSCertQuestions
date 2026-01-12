"""
Quick test script to verify scraping without generating full PDF
Tests the first 5 questions to verify selectors are working
"""

from exam_crawler import ExamCrawler
import time

def test_scraping():
    print("=" * 60)
    print("Testing Exam Crawler - First 5 Questions")
    print("=" * 60)
    print("\nIMPORTANT: Close all Brave browser windows before continuing!")
    input("Press Enter when ready...")
    
    crawler = ExamCrawler()
    
    try:
        # Setup browser
        crawler.setup_browser()
        
        # Navigate to exam
        EXAM_URL = "https://www.examprepper.co/exam?id=njuINSsk74CS9paSWEQG"
        crawler.navigate_to_exam(EXAM_URL)
        
        print("\nPlease verify you're on the exam page.")
        print("Testing will start in 5 seconds...")
        time.sleep(5)
        
        # Test first 5 questions
        print("\n" + "=" * 60)
        print("Testing question scraping...")
        print("=" * 60 + "\n")
        
        for i in range(5):
            print(f"\n--- Testing Question {i+1} ---")
            
            # Scrape question
            question = crawler.scrape_question()
            
            if question:
                print(f"✓ Question Number: {question['number']}")
                print(f"✓ Question Text ({len(question['question'])} chars):")
                print(f"  {question['question'][:200]}...")
                print(f"✓ Options Found: {len(question['options'])}")
                for opt in question['options']:
                    print(f"  - {opt[:100]}")
            else:
                print("✗ Failed to scrape question")
                break
            
            # Click Next (to answer)
            print("\n→ Clicking Next (to see answer)...")
            time.sleep(1)  # Brief pause before clicking
            if not crawler.click_next():
                print("✗ Failed to click Next - trying to continue...")
                # Don't break, try to see what's on the page
                try:
                    page_text = crawler.driver.find_element(By.TAG_NAME, "body").text[:500]
                    print(f"Page content: {page_text}")
                except:
                    pass
            
            time.sleep(1)
            
            # Click Next (to next question)
            print("→ Clicking Next (to go to next question)...")
            if not crawler.click_next():
                print("✗ Failed to click Next - stopping test")
                break
            
            time.sleep(1)
        
        print("\n" + "=" * 60)
        print("Test Complete!")
        print("=" * 60)
        print(f"\nSuccessfully tested {len(crawler.questions)} questions")
        
        if len(crawler.questions) == 5:
            print("\n✓ All selectors working correctly!")
            print("You can now run the full crawler to get all 529 questions.")
        else:
            print("\n⚠ Some issues detected. Please review the output above.")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        input("\nPress Enter to close browser...")
        crawler.close()

if __name__ == "__main__":
    test_scraping()
