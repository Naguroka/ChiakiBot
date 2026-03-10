import time
import random
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException, StaleElementReferenceException
from selenium.webdriver.common.action_chains import ActionChains
from multiprocessing import Process

# Path to the answers file
ANSWERS_FILE = "chiaki_answers.txt"

# Load answers from the file
def load_answers():
    answers = {}
    try:
        with open(ANSWERS_FILE, "r") as file:
            for line in file:
                line = line.strip()
                if line:
                    parts = line.split("|", 1)
                    if len(parts) == 2:
                        image_src, character_name = parts
                        answers[image_src] = character_name
    except FileNotFoundError:
        pass
    return answers

# Save a new correct answer to the file
def save_correct_answer(image_src, character_name):
    answers = load_answers()
    if image_src in answers:
        return
    with open(ANSWERS_FILE, "a") as file:
        file.write(f"{image_src}|{character_name}\n")

# Check for the answer in the file multiple times
def check_answer_multiple_times(image_src):
    for _ in range(3):
        answers = load_answers()
        if image_src in answers:
            return answers[image_src]
    return None

# Restart the quiz if necessary
def restart_quiz(driver):
    try:
        # Check for "Try again" button and click it
        try:
            try_again_button = WebDriverWait(driver, 1).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "p.uk-text-center a.uk-button.uk-button-default"))
            )
            if try_again_button.is_displayed() and try_again_button.is_enabled():
                print("Found 'Try again' button. Clicking it...")
                driver.execute_script("arguments[0].scrollIntoView();", try_again_button)
                try_again_button.click()
            else:
                print("Using JavaScript to click 'Try again' button.")
                driver.execute_script("arguments[0].click();", try_again_button)
            time.sleep(1)
        except (TimeoutException, Exception) as e:
            print(f"No 'Try again' button found or error clicking it: {e}")

        # Check for "Begin quiz" button and click it
        try:
            begin_quiz_button = WebDriverWait(driver, 1).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "button.uk-button.uk-button-primary[name='begin']"))
            )
            if begin_quiz_button.is_displayed() and begin_quiz_button.is_enabled():
                print("Found 'Begin quiz' button. Clicking it...")
                driver.execute_script("arguments[0].scrollIntoView();", begin_quiz_button)
                begin_quiz_button.click()
            else:
                print("Using JavaScript to click 'Begin quiz' button.")
                driver.execute_script("arguments[0].click();", begin_quiz_button)
            time.sleep(1)
        except (TimeoutException, Exception) as e:
            print(f"No 'Begin quiz' button found or error clicking it: {e}")
    except Exception as e:
        print(f"Error in restart_quiz: {e}")

# Process for handling one client in data collection mode
def run_client(client_id):
    driver = webdriver.Chrome()
    driver.get("https://chiaki.site/?/quiz")

    try:
        while True:
            restart_quiz(driver)

            try:
                quiz_image_element = driver.find_element(By.CSS_SELECTOR, "#quiz_image img")
                image_src = quiz_image_element.get_attribute("src")
            except NoSuchElementException:
                continue

            if not image_src or image_src == "None":
                continue

            character_name = check_answer_multiple_times(image_src)
            if character_name:
                buttons = driver.find_elements(By.CSS_SELECTOR, "button.quiz-button")
                for button in buttons:
                    if character_name in button.text:
                        button.click()
                        break
                continue

            buttons = driver.find_elements(By.CSS_SELECTOR, "button.quiz-button")
            if buttons:
                random.choice(buttons).click()
                try:
                    correct_button = WebDriverWait(driver, 3).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, "button.quiz-button.correct"))
                    )
                    character_name = correct_button.text.strip()
                    save_correct_answer(image_src, character_name)
                except TimeoutException:
                    pass
            time.sleep(0.2)

    except KeyboardInterrupt:
        driver.quit()
    finally:
        driver.quit()

def play_mode():
    driver = webdriver.Chrome()
    driver.get("https://chiaki.site/?/quiz")

    last_image_src = None  # Track the last processed image ID

    try:
        while True:
            try:
                # Locate the quiz image element
                quiz_image_element = WebDriverWait(driver, 5).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "#quiz_image img"))
                )
                image_src = quiz_image_element.get_attribute("src")
                print(f"Current Image ID: {image_src}")

                # Skip if it's the same image as last time
                if image_src == last_image_src or not image_src or image_src == "None":
                    time.sleep(1)  # Brief pause before checking again
                    continue

                # Update the last image ID
                last_image_src = image_src

                # Check the answers file for a match
                character_name = check_answer_multiple_times(image_src)
                if character_name:
                    print(f"Found in answers file: {image_src} -> {character_name}")
                    buttons = driver.find_elements(By.CSS_SELECTOR, "button.quiz-button")
                    for button in buttons:
                        if character_name.strip() == button.text.strip():
                            print(f"Clicking correct button: {button.text.strip()}")
                            driver.execute_script("arguments[0].click();", button)
                            time.sleep(2)  # Wait for the next question to load
                            break
                else:
                    print(f"Image ID {image_src} not found in answers file.")
                    # Select a random answer if not known
                    buttons = driver.find_elements(By.CSS_SELECTOR, "button.quiz-button")
                    if buttons:
                        random_button = random.choice(buttons)
                        print(f"Randomly selecting: {random_button.text.strip()}")
                        driver.execute_script("arguments[0].click();", random_button)
                        try:
                            correct_button = WebDriverWait(driver, 5).until(
                                EC.presence_of_element_located((By.CSS_SELECTOR, "button.quiz-button.correct"))
                            )
                            character_name = correct_button.text.strip()
                            save_correct_answer(image_src, character_name)
                            print(f"New correct answer saved: {image_src} -> {character_name}")
                        except TimeoutException:
                            print(f"Correct answer not found for image: {image_src}")
                    time.sleep(2)  # Wait for the next question to load

            except TimeoutException:
                print("Image not found. Retrying...")
                time.sleep(1)  # Brief pause before retrying
                continue
            except StaleElementReferenceException:
                print("Stale element encountered. Retrying...")
                time.sleep(1)  # Brief pause before retrying
                continue

    except KeyboardInterrupt:
        driver.quit()
    finally:
        driver.quit()


# Main function
def main():
    print("Select mode:")
    print("1. Data Collection Mode")
    print("2. Play Mode")
    mode = input("Enter your choice (1 or 2): ")

    if mode == "1":
        num_clients = 10
        processes = []

        for client_id in range(num_clients):
            p = Process(target=run_client, args=(client_id,))
            p.start()
            processes.append(p)

        for p in processes:
            p.join()
    elif mode == "2":
        play_mode()
    else:
        print("Invalid choice. Exiting...")

if __name__ == "__main__":
    main()
