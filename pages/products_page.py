from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

from utils.logger import get_logger
from utils.config import load_config

log = get_logger("products_page")


class ProductsPage:
    def __init__(self, driver):
        self.driver = driver
        cfg = load_config()
        self.PKG = cfg["app"]["package"]
        self.timeout = cfg["timeout"]["element"]
        self.TITLE = (AppiumBy.ID, f"{self.PKG}:id/productTV")

    # def get_products(self, timeout):
    #     el = WebDriverWait(self.driver, timeout or self.timeout).until(
    #         EC.visibility_of_element_located(*self.TITLE)
    #     ).text
    #     return el

    def is_login_success(self, timeout=None):
        """ 根据产品是否出现，判断登录是否成功 """
        # 内部消化异常， return 真正的 True / False
        try:
            WebDriverWait(self.driver, timeout or self.timeout).until(
                EC.visibility_of_element_located(self.TITLE)
            )
            return True
        except TimeoutException:
            return False
