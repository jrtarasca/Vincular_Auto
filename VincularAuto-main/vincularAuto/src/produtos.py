import time

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC

import config


# ── Utilitários ───────────────────────────────────────────────────────────────

def _click_js(driver, el):
    driver.execute_script("arguments[0].click();", el)


def fechar_overlays(driver):
    """Fecha banners de cookies, toasts e widgets de chat."""
    seletores = [
        (By.XPATH, "//button[contains(.,'Aceitar') and contains(.,'cookies')]"),
        (By.XPATH, "//button[contains(.,'Fechar') or contains(.,'OK') "
                   "or contains(.,'Ok') or contains(.,'Entendi')]"),
        (By.CSS_SELECTOR, "[data-testid*='close'], .close, .btn-close, "
                          ".toast button, [aria-label*='fechar' i]"),
        (By.CSS_SELECTOR, "[id*='intercom'], [class*='crisp-'], [class*='tawk-']"),
    ]
    for by, sel in seletores:
        try:
            for el in driver.find_elements(by, sel):
                if el.is_displayed():
                    driver.execute_script("arguments[0].click();", el)
                    time.sleep(0.1)
        except Exception:
            pass


# ── Navegação ─────────────────────────────────────────────────────────────────

def abrir_pagina_produtos(driver, wait):
    try:
        cad = wait.until(EC.element_to_be_clickable(
            (By.XPATH, "//button[contains(.,'Cadastros')]")))
        _click_js(driver, cad)
        time.sleep(0.3)

        prod = wait.until(EC.element_to_be_clickable(
            (By.XPATH, "//a[contains(.,'Produtos') and contains(@href,'produtos.php')]")))
        _click_js(driver, prod)
    except Exception:
        driver.get(config.URL_PRODUTOS)

    wait.until(EC.url_contains("produtos.php"))
    time.sleep(0.5)
    fechar_overlays(driver)
    print("✅ Página de Produtos aberta.")


# ── Busca ─────────────────────────────────────────────────────────────────────

def _localizar_input(driver, wait):
    """Retorna o input de busca da listagem (não o global do topo)."""
    css = "input[placeholder*='Pesquisar'][placeholder*='código'], input[type='search']"
    candidates = [el for el in driver.find_elements(By.CSS_SELECTOR, css)
                  if el.is_displayed() and el.is_enabled()]
    if not candidates:
        candidates = [wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, css)))]
    candidates.sort(key=lambda e: (e.location.get("y", 0), -e.size.get("width", 0)))
    return candidates[-1]


def buscar_sku(driver, wait, sku: str):
    inp = _localizar_input(driver, wait)
    inp.click()
    inp.send_keys(Keys.CONTROL, "a")
    inp.send_keys(Keys.DELETE)
    time.sleep(0.08)
    for chunk in [sku[i:i+20] for i in range(0, len(sku), 20)]:
        inp.send_keys(chunk)
        time.sleep(0.03)
    inp.send_keys(Keys.ENTER)
    time.sleep(config.WAIT_AFTER_SEARCH)


# ── Seleção ───────────────────────────────────────────────────────────────────

def _esperar_tabela_estavel(driver, wait, max_wait=4.0, settle=0.3) -> int:
    try:
        wait.until(EC.presence_of_element_located((By.XPATH, "//table//tbody")))
    except Exception:
        return 0

    end, last, stable_since = time.time() + max_wait, -1, None
    while time.time() < end:
        count = len(driver.find_elements(By.XPATH, "//table//tbody//tr"))
        now   = time.time()
        if count == last:
            stable_since = stable_since or now
            if now - stable_since >= settle:
                return count
        else:
            last, stable_since = count, None
        time.sleep(0.08)
    return len(driver.find_elements(By.XPATH, "//table//tbody//tr"))


def _contar_checkboxes(driver) -> tuple[int, int]:
    try:
        return driver.execute_script("""
            const cbs = Array.from(document.querySelectorAll('table tbody tr'))
                            .map(r => r.querySelector('input[type="checkbox"]'))
                            .filter(Boolean);
            return [cbs.filter(b => b.checked).length, cbs.length];
        """)
    except Exception:
        boxes = driver.find_elements(By.XPATH, "//table//tbody//tr//input[@type='checkbox']")
        return sum(1 for b in boxes if b.is_selected()), len(boxes)


def _marcar_linha_a_linha(driver) -> bool:
    try:
        marcados, total = driver.execute_script("""
            const rows = Array.from(document.querySelectorAll('table tbody tr'));
            let total = 0, marcados = 0;
            for (const r of rows) {
                const cb = r.querySelector('input[type="checkbox"]');
                if (cb) { total++; if (!cb.checked) cb.click(); if (cb.checked) marcados++; }
            }
            return [marcados, total];
        """)
        return marcados >= total > 0
    except Exception:
        return False


def _botao_selecionar_todos(driver):
    candidatos = [
        (By.CSS_SELECTOR, "[aria-label*='Selecionar todos' i]"),
        (By.CSS_SELECTOR, "[title*='Selecionar todos' i]"),
        (By.XPATH, "(//input[@type='checkbox' and not(ancestor::tbody)])[1]"),
        (By.CSS_SELECTOR, "[role='checkbox']"),
    ]
    for by, sel in candidatos:
        try:
            el = driver.find_element(by, sel)
            if el.is_displayed():
                return el
        except Exception:
            pass
    return None


def selecionar_todos(driver, wait) -> bool:
    """
    Garante que todos os resultados estão marcados.
    Retorna False se não houver resultados.
    """
    if _esperar_tabela_estavel(driver, wait) == 0:
        return False

    for tentativa in range(1, config.MAX_RETRIES + 1):
        checked, total = _contar_checkboxes(driver)

        if total > 0 and checked >= total:
            print(f"  ☑️  {checked}/{total} selecionados.")
            return True

        ctrl = _botao_selecionar_todos(driver)
        if ctrl:
            try:
                driver.execute_script("arguments[0].scrollIntoView({block:'center'});", ctrl)
                time.sleep(0.1)
                _click_js(driver, ctrl)
                time.sleep(config.WAIT_AFTER_SELECT)
            except Exception:
                pass

        checked, total = _contar_checkboxes(driver)
        if total > 0 and checked >= total:
            return True

        if _marcar_linha_a_linha(driver):
            return True

        if tentativa < config.MAX_RETRIES:
            time.sleep(0.2)

    print("  ⚠️  Seleção incompleta após tentativas.")
    return False


# ── Sincronização de estoque ───────────────────────────────────────────────────

def _clicar_botao_sincronizar(driver, wait, timeout=10):
    """Clica no botão 'Sincronizar estoque do sistema na loja virtual' da barra de ações."""
    from selenium.webdriver.support.ui import WebDriverWait
    w = WebDriverWait(driver, timeout)
    seletores = [
        (By.CSS_SELECTOR,
         '[title="Sincronizar estoque do sistema na loja virtual"],'
         '[data-original-title="Sincronizar estoque do sistema na loja virtual"],'
         '[data-i18n="Produto:action.main.synchronizeStock.text"]'),
        (By.XPATH,
         "//*[@title='Sincronizar estoque do sistema na loja virtual'"
         " or @data-original-title='Sincronizar estoque do sistema na loja virtual']"),
        (By.XPATH,
         "//span[contains(.,'Sincronizar estoque do sistema na loja virtual')]"
         "/ancestor::*[self::a or self::button][1]"),
    ]
    for by, sel in seletores:
        try:
            el = w.until(EC.element_to_be_clickable((by, sel)))
            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
            time.sleep(0.2)
            _click_js(driver, el)
            time.sleep(1.0)
            return
        except Exception:
            continue
    raise RuntimeError("Botão 'Sincronizar estoque do sistema na loja virtual' não encontrado.")


def _selecionar_campo_modal(driver, wait, label: str, valor: str, timeout=10):
    """
    Dentro do modal de sincronização, localiza o <select> associado ao `label`
    e escolhe a opção com texto `valor`. Fallback: clica no elemento com o texto.
    """
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support.ui import Select
    w = WebDriverWait(driver, timeout)

    # Tenta encontrar um <select> próximo ao label
    xpaths_select = [
        f"//label[contains(.,'{label}')]/following-sibling::select[1]",
        f"//label[contains(.,'{label}')]/..//select",
        f"//*[contains(.,'{label}')]/following::select[1]",
        f"//*[contains(text(),'{label}')]/following::select[1]",
    ]
    for xpath in xpaths_select:
        try:
            sel_el = w.until(EC.presence_of_element_located((By.XPATH, xpath)))
            Select(sel_el).select_by_visible_text(valor)
            time.sleep(0.5)
            return
        except Exception:
            continue

    # Fallback: clicar no elemento com o texto exato
    xpaths_click = [
        f"//option[normalize-space(.)='{valor}']",
        f"//a[normalize-space(.)='{valor}']",
        f"//li[normalize-space(.)='{valor}']",
        f"//*[normalize-space(.)='{valor}']",
    ]
    for xpath in xpaths_click:
        try:
            el = w.until(EC.element_to_be_clickable((By.XPATH, xpath)))
            if el.is_displayed():
                _click_js(driver, el)
                time.sleep(0.5)
                return
        except Exception:
            continue

    raise RuntimeError(f"Não foi possível selecionar '{valor}' no campo '{label}'.")


def sincronizar_estoque_lojas(driver, wait):
    """
    Executado uma vez após todos os SKUs serem selecionados.
    Fluxo:
      1. Clica em 'Sincronizar estoque do sistema na loja virtual'
      2. No modal: 'Sincronizar estoque da:' → Mercado Livre
      3. No modal: 'Sincronizar saldo de estoque do depósito:' → Geral
    """
    print("\n🔄 Sincronizando estoque na loja virtual...")

    _clicar_botao_sincronizar(driver, wait)
    print("  ✔ Modal de sincronização aberto")

    _selecionar_campo_modal(
        driver, wait,
        label="Sincronizar estoque da:",
        valor="Mercado Livre",
    )
    print("  ✔ 'Sincronizar estoque da: Mercado Livre' selecionado")

    _selecionar_campo_modal(
        driver, wait,
        label="Sincronizar saldo de estoque do depósito:",
        valor="Geral",
    )
    print("  ✔ 'Sincronizar saldo de estoque do depósito: Geral' selecionado")

    _confirmar_modal(driver, wait)
    print("  ✔ 'Sincronizar estoque' clicado")

    _clicar_sincronizar_opcional(driver, wait)
    print("  ✅ Sincronização concluída.")


def _confirmar_modal(driver, wait, timeout=10):
    """Clica no botão 'Sincronizar estoque' que confirma o modal."""
    from selenium.webdriver.support.ui import WebDriverWait
    w = WebDriverWait(driver, timeout)
    seletores = [
        # Alvo principal: botão com classe Button--primary e texto exato
        (By.XPATH,
         "//button[contains(@class,'Button--primary')"
         " and normalize-space(.)='Sincronizar estoque']"),
        # Fallback por texto
        (By.XPATH, "//button[normalize-space(.)='Sincronizar estoque']"),
        # Fallback por classe primária genérica
        (By.XPATH,
         "//button[contains(@class,'button-default')"
         " and normalize-space(.)='Sincronizar estoque']"),
    ]
    for by, sel in seletores:
        try:
            el = w.until(EC.element_to_be_clickable((by, sel)))
            if el.is_displayed():
                driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
                time.sleep(0.2)
                _click_js(driver, el)
                time.sleep(1.5)
                return
        except Exception:
            continue
    raise RuntimeError("Botão 'Sincronizar estoque' de confirmação não encontrado.")


def _clicar_sincronizar_opcional(driver, wait, timeout=5):
    """Clica em <button class='Button--primary'>Sincronizar</button> se aparecer; ignora se não."""
    try:
        from selenium.webdriver.support.ui import WebDriverWait
        w = WebDriverWait(driver, timeout)
        el = w.until(EC.element_to_be_clickable((
            By.XPATH,
            "//button[contains(@class,'Button--primary')"
            " and normalize-space(.)='Sincronizar']",
        )))
        if el.is_displayed():
            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
            time.sleep(0.2)
            _click_js(driver, el)
            time.sleep(1.0)
            print("  ✔ Botão 'Sincronizar' adicional clicado")
    except Exception:
        pass
