""" 页面对象层，封装 APP 的元素定位和页面操作 """
""" PO 模式，用例只调 method ，不动定位表达式，页面变了只改这里，不改用例 """
from pages.base_page import BasePage
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from utils import config
from utils import logger

log = logger.get_logger("Home_page")


class HomePage(BasePage):
    """ 封装首页，用以跳转至登录界面 """
    def __init__(self, driver):
        super().__init__(driver)
        # self.driver = driver
        # cfg = config.load_config()
        # self.PKG = cfg["app"]["package"]
        # self.timeout = cfg["timeout"]["element"]

    # def _click(self, locator):
    #     """ 根据 locator 进行点击 """
    #     log.info("等待并且点击: %s", locator)
    #     WebDriverWait(self.driver, self.timeout).until(
    #         EC.element_to_be_clickable(locator)
    #     ).click()

    def tap_menu(self):
        """ 点击左上角菜单 """
        self._click((AppiumBy.ID, f"{self.PKG}:id/menuIV"))

    def tap_log_in(self):
        """ 点击菜单页面的登录 """
        self._click((AppiumBy.ACCESSIBILITY_ID, "Login Menu Item"))
