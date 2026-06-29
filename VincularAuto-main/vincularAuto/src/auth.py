import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
import config


def _click_js(driver, el):
    driver.execute_script("arguments[0].click();", el)


def _first_clickable(wait, selectors):
    for by, sel in selectors:
        try:
            return wait.until(EC.element_to_be_clickable((by, sel)))
        except Exception:
            continue
    raise RuntimeError("Elemento de login não encontrado.")


def _switch_into_login_iframe(driver):
    for frame in driver.find_elements(By.TAG_NAME, "iframe"):
        driver.switch_to.default_content()
        try:
            driver.switch_to.frame(frame)
            driver.find_element(By.XPATH,
                "//input[@type='email' or @name='email' "
                "or contains(@placeholder,'E-mail') or contains(@placeholder,'usuário')]")
            return
        except Exception:
            continue
    driver.switch_to.default_content()


def fazer_login(driver, wait):
    EMAIL_SEL = [
        (By.XPATH, "//input[@type='email' or @name='email' "
                   "or contains(@placeholder,'E-mail') or contains(@placeholder,'usuário')]"),
        (By.CSS_SELECTOR, "input[type='email'], input[name='email'], form input[type='text']"),
    ]
    SENHA_SEL = [
        (By.XPATH, "//input[@type='password' or @name='senha']"),
        (By.CSS_SELECTOR, "input[type='password']"),
    ]
    BTN_SEL = [
        (By.XPATH, "//button[@type='submit' or contains(.,'Entrar') or contains(.,'Acessar')]"),
        (By.CSS_SELECTOR, "form button[type='submit']"),
    ]

    driver.get(config.URL_LOGIN)
    time.sleep(0.7)
    _switch_into_login_iframe(driver)

    def _preencher():
        email = _first_clickable(wait, EMAIL_SEL)
        email.clear(); email.send_keys(config.EMAIL)

        senha = _first_clickable(wait, SENHA_SEL)
        senha.clear(); senha.send_keys(config.SENHA)

        btn = _first_clickable(wait, BTN_SEL)
        _click_js(driver, btn)

    try:
        _preencher()
    except Exception:
        driver.switch_to.default_content()
        _preencher()

    driver.switch_to.default_content()

    try:
        wait.until(EC.url_contains("inicio"))
    except Exception:
        driver.get(config.URL_INICIO)
        wait.until(EC.url_contains("inicio"))

    time.sleep(0.7)
    print("✅ Login realizado.")
