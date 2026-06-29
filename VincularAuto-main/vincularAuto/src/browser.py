from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.action_chains import ActionChains
import config


def criar_driver() -> tuple[webdriver.Chrome, WebDriverWait, ActionChains]:
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_experimental_option("detach", True)

    driver  = webdriver.Chrome(options=options)
    wait    = WebDriverWait(driver, config.TIMEOUT)
    actions = ActionChains(driver)
    return driver, wait, actions
