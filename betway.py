from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver import ActionChains
import undetected_chromedriver as uc
import threading
import time
import random
import re
import pytesseract
from PIL import Image, ImageOps, ImageEnhance
from io import BytesIO

# Path to tesseract
pytesseract.pytesseract.tesseract_cmd = r"C:\\Users\\Work\\AppData\\Local\\Programs\\Tesseract-OCR\\tesseract.exe"

# Credentials
MOBILE_NUMBER = '630544086'
PASSWORD = 'Pontsho@18'

# Start Chrome
options = uc.ChromeOptions()
options.add_argument("--start-maximized")
driver = uc.Chrome(options=options)
wait = WebDriverWait(driver, 30)
iframe = None
stop_flag = False

class RandomBetPlacer:
    def __init__(self, driver, iframe, min_rounds=2, max_rounds=5, wait_time=30):
        self.driver = driver
        self.iframe = iframe
        self.wait = WebDriverWait(driver, wait_time)
        self.rounds_to_wait = random.randint(min_rounds, max_rounds)
        self.current_round = 0
        self.bet_amount = "2"

    def reset_rounds(self, min_rounds=2, max_rounds=3):
        self.rounds_to_wait = random.randint(min_rounds, max_rounds)
        self.current_round = 0

    def should_place_bet(self):
        self.current_round += 1
        if self.current_round >= self.rounds_to_wait:
            self.current_round = 0
            self.rounds_to_wait = random.randint(2, 3)
            return True
        return False

    def place_bet(self, amount=None):
        if amount:
            self.bet_amount = amount

        try:
            self.driver.switch_to.default_content()
            self.driver.switch_to.frame(self.iframe)

            bet_buttons = self.driver.find_elements(By.CSS_SELECTOR, ".bets-opt-list .bet-opt")
            for btn in bet_buttons:
                if btn.text.strip() == self.bet_amount:
                    self.driver.execute_script("arguments[0].click();", btn)
                    time.sleep(0.5)
                    break

            bet_button = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button.bet.btn-success")))
            self.driver.execute_script("arguments[0].click();", bet_button)
            print(f"🎯 Placed bet of {self.bet_amount} ZAR")
            return True
        except Exception as e:
            print(f"❌ Error placing bet: {e}")
            return False

# OCR Multiplier Reader

def get_multiplier(image):
    try:
        gray = ImageOps.grayscale(image)
        enhancer = ImageEnhance.Contrast(gray)
        enhanced = enhancer.enhance(3)
        resized = enhanced.resize((gray.width * 3, gray.height * 3), Image.Resampling.LANCZOS)
        thresholded = resized.point(lambda p: 255 if p > 160 else 0)
        text = pytesseract.image_to_string(thresholded, config='--psm 7 -c tessedit_char_whitelist=0123456789.xX')
        cleaned = re.sub(r'[^0-9.x]', '', text.lower())
        match = re.search(r"(\d+(\.\d+)?)", cleaned)
        if match:
            return float(match.group(1))
    except:
        pass
    return None


def monitor_multiplier(target_multiplier):
    global stop_flag
    while not stop_flag:
        try:
            driver.switch_to.default_content()
            driver.switch_to.frame(iframe)
            screenshot = driver.get_screenshot_as_png()
            image = Image.open(BytesIO(screenshot))
            left, top, right, bottom = 765, 333, 960, 400
            cropped = image.crop((left, top, right, bottom))
            multiplier = get_multiplier(cropped)

            if multiplier:
                print(f"📈Multiplier: {multiplier}x")
                if multiplier >= target_multiplier:
                    if cash_out():
                        print("🏆 Successfully cashed out!")
                        stop_flag = True
                        break
            else:
                print("⏳ Multiplier not found. Waiting...")

            time.sleep(0.1)

        except Exception as e:
            print(f"Error in monitoring: {e}")
            break


def cash_out():
    try:
        driver.switch_to.default_content()
        driver.switch_to.frame(iframe)

        buttons = driver.find_elements(By.CSS_SELECTOR, "button.btn-warning.cashout")

        for button in buttons:
            try:
                text = button.text.strip().lower()
                visible = button.is_displayed()
                if visible and ("cash out" in text or "cash" in text):
                    ActionChains(driver).move_to_element(button).pause(0.01).click().perform()
                    time.sleep(0.05)
                    ActionChains(driver).move_to_element(button).pause(0.01).click().perform()
                    print("✅Cashed out!")
                    return True
            except Exception:
                continue

        print("No visible cash out button found.")
        return False

    except Exception as e:
        print(f"Error cashing out: {e}")
        return False

try:
    driver.get("https://www.betway.co.za")
    time.sleep(5)

    mobile_field = wait.until(EC.presence_of_element_located((By.ID, 'MobileNumber')))
    for char in MOBILE_NUMBER:
        mobile_field.send_keys(char)
        time.sleep(random.uniform(0.1, 0.25))

    password_field = wait.until(EC.presence_of_element_located((By.ID, 'Password')))
    for char in PASSWORD:
        password_field.send_keys(char)
        time.sleep(random.uniform(0.1, 0.25))

    login_button = wait.until(EC.element_to_be_clickable((By.ID, 'Login')))
    login_button.click()

    WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(),'Deposit')]")))
    print("✅ Logged in successfully!")

    driver.get("https://www.betway.co.za/lobby/casino-games/launchgame/casino-games/trending/aviator?IsLoggedIn=true")
    time.sleep(5)

    input("👉 Close any popups manually, then press ENTER to continue...")
    driver.execute_script("window.scrollTo(0, 0);")
    time.sleep(3)

    iframes = driver.find_elements(By.TAG_NAME, "iframe")

    for index, frm in enumerate(iframes):
        driver.switch_to.default_content()
        driver.switch_to.frame(frm)
        time.sleep(1)
        if driver.find_elements(By.CSS_SELECTOR, ".bet.btn-success"):
            iframe = frm
            break

    if not iframe:
        print("❌ Aviator game not found.")
    else:
        target_multiplier = 1.1
        bet_placer = RandomBetPlacer(driver, iframe)

        while True:
            stop_flag = False

            if bet_placer.should_place_bet():
                print("🎯 Time to place a bet!")
                
                if bet_placer.place_bet("2"):
                    print(f"⏳ Monitoring multiplier to cash out at {target_multiplier}x")

                    monitor_thread = threading.Thread(target=monitor_multiplier, args=(target_multiplier,))
                    monitor_thread.start()
                    monitor_thread.join(timeout=30)

                    if not stop_flag:
                        print("⏰ Timeout reached. No cash out.")
                    else:
                        print("✅ Round complete.")

                else:
                    print("❌ Failed to place bet. Retrying in 5 seconds...")
                    time.sleep(5)
                    continue

            else:
                print("🚫 Not betting this round. Skipping monitoring and waiting...")
                time.sleep(5)

            time.sleep(3)

except Exception as e:
    print(f"❌ Main error: {e}")

finally:
    pass

 

















