import time
import requests


def test_login(driver):
    driver.get("https://shop.example.com/login")
    time.sleep(3)
    requests.post("https://shop.example.com/api/orders", json={"date": "2027-03-15"})
