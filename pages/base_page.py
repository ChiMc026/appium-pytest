from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from utils import logger
from utils import config

log = logger.get_logger("base_page")


class BasePage:
    def __init__(self, driver):
        self.driver = driver
        cfg = config.load_config()
        self.PKG = cfg["app"]["package"]
        self.timeout = cfg["timeout"]["element"]

    def _click(self, locator):
        """ 根据 locator 等待可点击后点击"""
        log.info("等待并且点击：%s", locator)
        WebDriverWait(self.driver, self.timeout).until(
            EC.element_to_be_clickable(locator)
        ).click()