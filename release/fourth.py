from seleniumbase import Driver
import time
import traceback
import base64

def extract_images(driver, count=6):
    is_success = False
    while not is_success:
        for i in range(count):
            try:
                driver.switch_to.frame(driver.find_element("xpath", f"/html/body/div[1]/div[4]/div[{i+1}]/iframe"))
                print("Switched to iframe")
                img_element = driver.find_element("xpath", "/html/body/div[1]/main/div[2]/img")
                img_url = img_element.get_attribute("src")
                
                if img_url.startswith("data:image/jpeg;base64,") or img_url.startswith("data:image/png;base64,") or img_url.startswith("data:image/jpg;base64,"):
                    base64_data = img_url.split(",")[1]
                    with open(f"./output/output_image_{i+1}_{int(time.time())}.png", "wb") as fh:
                        fh.write(base64.b64decode(base64_data))
                    print(f"Image saved as output_image_{i+1}.png")
                    is_success = True
                else:
                    print("Image URL is not in base64 format")
            except Exception as e:
                print(f"Error extracting image {i+1}")
            driver.switch_to.default_content()  # Switch back to the main content
            print("Switched back to main content")
            driver.switch_to.frame(driver.find_element("xpath", "/html/body/div[3]/div[3]/div[1]/div[2]/div[1]/div[1]/iframe"))
            print("Switched to iframe")

def generation(driver,prompt,style="default"):
    driver.find_element("xpath", "/html/body/div[1]/div[1]/div[2]/div/div[2]/div[1]/textarea").clear()
    driver.find_element("xpath", "/html/body/div[1]/div[1]/div[2]/div/div[2]/div[1]/textarea").send_keys(prompt)  # Enter a test prompt
    print("Prompt entered")

    driver.find_element("xpath", "/html/body/div[1]/div[3]/div[1]/button").click()  # Click the "Generate" button inside the iframe
    print("Generate button clicked")
    time.sleep(30)

def set_style(driver, style="default"):
    # show style list with numbers
    styles = []
    print("Available styles:")
    style_elements = driver.find_elements("xpath", "/html/body/div[1]/div[1]/div[4]/div/div[2]/select/option")
    for i, style_element in enumerate(style_elements):
        style_value = style_element.get_attribute("value")
        style_text = style_element.text
        styles.append(style_value)
        print(f"{i+1}. {style_text} ({style_value})")
    print("Please select a style by entering the number")
    
    if style == "default":
        style_choice = input("Enter the number of the style you want to use (default is 1): ").strip()
        if not style_choice:
            style_choice = "1"
    else:
        style_choice = "2"
    # path /html/body/div[1]/div[1]/div[4]/div/div[2]/select
    style_select = driver.find_element("xpath", "/html/body/div[1]/div[1]/div[4]/div/div[2]/select")
    #select a style
    style_select.click()
    time.sleep(1)  # Wait for the dropdown to open
    # option path - /html/body/div[1]/div[1]/div[4]/div/div[2]/select/option[1], /html/body/div[1]/div[1]/div[4]/div/div[2]/select/option[2], ...
    style_option = driver.find_element("xpath", f"/html/body/div[1]/div[1]/div[4]/div/div[2]/select/option[{int(style_choice)}]")
    style_option.click()
    print(f"Style selected: {styles[int(style_choice) - 1]}")
    time.sleep(1)  # Wait for the style to be applied

def play(driver):
    while True:
        option = input("Enter the prompt (or 'q' to quit): ")
        if option == 'q':
            break
        if option.strip() == "":
            option = "girl"
        set_style(driver)
        generation(driver, option)  
        extract_images(driver)      
        driver.get_screenshot_as_file("screenshot.png")
        print("Screenshot taken")

url = "https://perchance.org/unrestricted-ai-image-generator"
try:
    # make this headless
    driver = Driver(uc=True, headless=True)

    driver.uc_open_with_reconnect('https://perchance.org', 1)
    print("Perchance page opened")

    time.sleep(2)  # Wait for the page to load

    driver.execute_script("window.localStorage.setItem('acceptedContentWarningForPage:/unrestricted-ai-image-generator', '1');")
    driver.execute_script("window.localStorage.setItem('sensitiveContentVisibility', 'warn');")
    driver.execute_script("window.localStorage.setItem('loglevel', 'WARN');")
    
    print("LocalStorage set")

    driver.uc_open_with_reconnect('https://41f5112f37305375402d19940b0741c1.perchance.org', 1)
    print("Page opened")

    time.sleep(2)  # Wait for the page to load

    driver.execute_script("window.localStorage.setItem('rememberedInput_P9hkcjnv92hfO2bf9hiu_numImages', '1');")
    print("LocalStorage set for number of images")

    driver.uc_open_with_reconnect('https://image-generation.perchance.org', 1)
    print("Image generation page opened")

    time.sleep(2)  # Wait for the page to load

    driver.execute_script("window.localStorage.setItem('okayToShowNsfwUntil', '2066299973569');")
    print("LocalStorage set for image generation page")

    driver.uc_open_with_reconnect(url, 1)
    print("Page opened")

    time.sleep(5)  # Wait for the page to load

    driver.switch_to.frame(driver.find_element("xpath", "/html/body/div[3]/div[3]/div[1]/div[2]/div[1]/div[1]/iframe"))
    print("Switched to iframe")

    time.sleep(1)  # Wait for the iframe to load

    set_style(driver, "test")  # Set default style

    generation(driver,"girl")

    extract_images(driver)

    play(driver)

    driver.quit()
    
except:
    traceback.print_exc()