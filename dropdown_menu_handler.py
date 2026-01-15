from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    ElementClickInterceptedException,
    TimeoutException,
    StaleElementReferenceException,
    ElementNotInteractableException
)
import time
import traceback



def wait_for_toast_to_disappear(driver, max_wait=3):
    """Wait for any toast notifications to disappear."""
    try:
        WebDriverWait(driver, max_wait).until(
            EC.invisibility_of_element_located((By.CSS_SELECTOR, "div.adm-toast-main"))
        )
        print("Toast disappeared")
        time.sleep(0.3)  # Small buffer
    except TimeoutException:
        pass  # No toast found or already gone
    except Exception:
        pass


def safe_click_element(driver, element, element_description="element"):
    """
    Safely click an element with multiple fallback strategies.
    
    Args:
        driver: Selenium WebDriver instance
        element: WebElement to click
        element_description: Description for logging
    
    Returns:
        bool: True if click succeeded, False otherwise
    """
    try:
        # Strategy 1: Regular click
        element.click()
        print(f"✓ Clicked {element_description} (regular click)")
        return True
    except (ElementClickInterceptedException, ElementNotInteractableException):
        try:
            # Strategy 2: JavaScript click (most reliable)
            driver.execute_script("arguments[0].click();", element)
            print(f"✓ Clicked {element_description} (JavaScript click)")
            return True
        except Exception as e:
            print(f"✗ Failed to click {element_description}: {e}")
            return False


def get_dropdown_element(driver, wait_time=10):
    """Find and return the dropdown element."""
    wait = WebDriverWait(driver, wait_time)
    return wait.until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "div.ant-select.ant-select-single"))
    )


def get_dropdown_items(driver, wait_time=10):
    """Get all dropdown menu items."""
    wait = WebDriverWait(driver, wait_time)
    return wait.until(
        EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div.ant-select-item.ant-select-item-option"))
    )


def extract_phone_numbers_from_dropdown(driver, data_extractor, report, actreport, sub_counter, wait_time=5):
    """
    Extract phone numbers from dropdown menu and process each one.
    
    Args:
        driver: Selenium WebDriver instance
        data_extractor: Function to extract data for each phone number
        report: Report object
        actreport: Activity report object
        wait_time: Maximum time to wait for elements (default: 10 seconds)
    
    Returns:
        list: List of phone number dictionaries
    """
    try:
        print("=" * 60)
        print("Starting dropdown extraction process")
        print("=" * 60)
        
        # Wait for page to stabilize
        time.sleep(2)
        
        # Wait for any initial toasts
        wait_for_toast_to_disappear(driver)
        
        # Step 1: Open the dropdown
        print("\n[1/4] Opening dropdown menu...")
        dropdown = get_dropdown_element(driver, wait_time)
        
        if not safe_click_element(driver, dropdown, "dropdown"):
            print("Failed to open dropdown")
            return []
        
        time.sleep(1)  # Wait for dropdown to expand
        
        # Step 2: Get all phone numbers
        print("\n[2/4] Fetching phone numbers...")
        dropdown_items = get_dropdown_items(driver, wait_time)
        
        phone_numbers = []
        for item in dropdown_items:
            try:
                phone_label = item.get_attribute("label")
                is_selected = "ant-select-item-option-selected" in item.get_attribute("class")
                
                phone_numbers.append({
                    "number": phone_label,
                    "is_selected": is_selected,
                    "element": item  # We'll refresh this reference before using
                })
                
                status = "✓ Selected" if is_selected else "○ Not selected"
                print(f"  {status}: {phone_label}")
            except Exception as e:
                print(f"  ✗ Error reading item: {e}")
                continue
        
        print(f"\n📊 Total: {len(phone_numbers)} phone numbers found")
        unselected_count = sum(1 for p in phone_numbers if not p["is_selected"])
        print(f"📋 To process: {unselected_count} phone numbers")
        
        # Step 3: Process each unselected phone number
        print("\n[3/4] Processing phone numbers...")
        processed_count = 0
        
        for index, phone_data in enumerate(phone_numbers, 1):

            print(f"  ℹ️  Currently selected - extracting data...")          
            print('=' * 60)
            
            try:
                time.sleep(6)
                # Wait for any toasts before interaction
                wait_for_toast_to_disappear(driver)
                
                # Re-fetch the dropdown items to avoid stale element references
                time.sleep(1)
                current_dropdown_items = get_dropdown_items(driver, wait_time)
                
                # Find the matching item by label
                target_item = None
                for item in current_dropdown_items:
                    if item.get_attribute("label") == phone_data["number"]:
                        target_item = item
                        break
                
                if not target_item:
                    print(f"  ✗ Could not find item for {phone_data['number']}")
                    continue
                
                # Click the phone number option
                if not safe_click_element(driver, target_item, f"phone number {phone_data['number']}"):
                    print(f"  ✗ Failed to select {phone_data['number']}")
                    continue
                
                print(f"  ✓ Selected: {phone_data['number']}")
                
                # Wait for page to update
                time.sleep(2)
                wait_for_toast_to_disappear(driver)
                
                # Extract data for this phone number
                print(f"  📊 Extracting data...")
                try:
                    sub_counter += 1
                    report, actreport= data_extractor(driver, phone_data['number'], report, actreport, sub_counter)
                    processed_count += 1
                    print(f"  ✓ Data extraction completed")
                except Exception as e:
                    print(f"  ✗ Data extraction failed: {e}")
                    traceback.print_exc()
                
                # Check if this is the last item
                if index < len(phone_numbers):
                    # Re-open dropdown for next iteration
                    print(f"  🔄 Re-opening dropdown for next number...")
                    time.sleep(1)
                    
                    try:
                        dropdown = get_dropdown_element(driver, wait_time)
                        if not safe_click_element(driver, dropdown, "dropdown"):
                            print("  ✗ Failed to re-open dropdown")
                            break
                        time.sleep(1)
                    except Exception as e:
                        print(f"  ✗ Error re-opening dropdown: {e}")
                        break
                
            except StaleElementReferenceException:
                print(f"  ⚠️  Element became stale for {phone_data['number']}, skipping...")
                sub_counter += 1
                report = report + f"\n{sub_counter}. {phone_data['number']}: Element became stale\n{'-'*44}\n"
                continue

            except TimeoutException as te:
                print(f"  ⏱️  Timeout during data extraction for {phone_data['number']}")
                print(f"  ⏱️  Details: {str(te)}")
                
                sub_counter += 1
                report = report + f"\n{sub_counter}. {phone_data['number']}: Timeout processing\n{'-'*44}\n"
                continue

            except Exception as e:
                print(f"  ✗ Error processing {phone_data['number']}: {type(e).__name__} - {str(e)}")

                sub_counter += 1
                report = report + f"\n{sub_counter}. {phone_data['number']}: Error processing\n{'-'*44}\n"
                continue

            
        
        # Step 4: Summary
        print("\n" + "=" * 60)
        print("[4/4] 📋 Processing Summary")
        print("=" * 60)
        print(f"✓ Successfully processed: {processed_count}/{unselected_count+1} phone numbers")
        print(f"Total phone numbers found: {len(phone_numbers)}")
        print("=" * 60)
        
        return report, sub_counter
        
    except TimeoutException:
        print("⏱️  Timeout: Dropdown elements took too long to load")
        return []
    except Exception as e:
        print(f"❌ Fatal error in extract_phone_numbers_from_dropdown: {type(e).__name__} - {str(e)}")
        traceback.print_exc()
        return []


# Optional: Wrapper function for easier use
def process_all_phone_numbers(driver, data_extractor, report, actreport):
    """
    Main entry point for processing all phone numbers.
    
    Example usage:
        process_all_phone_numbers(driver, my_data_extractor, report, actreport)
    """
    try:
        phone_numbers = extract_phone_numbers_from_dropdown(
            driver, 
            data_extractor, 
            report, 
            actreport
        )
        return phone_numbers
    except Exception as e:
        print(f"Error in process_all_phone_numbers: {e}")
        return []