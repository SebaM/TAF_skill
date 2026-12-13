from selenium.webdriver.common.by import By


class LoginPage:
    def submit(self, driver):
        driver.find_element(By.XPATH, "/html/body/div[2]/form/button").click()
