from pages.base_page import BasePage
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

from utils.logger import get_logger
from utils.config import load_config

log = get_logger("login_page")


class LoginPage(BasePage):
    def __init__(self, driver) -> None:
        # self.driver = driver
        # cfg = load_config()
        # self.PKG = cfg["app"]["package"]
        # self.timeout = cfg["timeout"]["element"]
        super().__init__(driver)
        # 将用户名输入框的定位进行抽取避免多次定义，使用时解包即可
        self.USERNAME_INPUT = (AppiumBy.ID, f"{self.PKG}:id/nameET")
        self.PASSWORD_INPUT = (AppiumBy.ID, f"{self.PKG}:id/passwordET")
        self.LOGIN_BUTTON = (AppiumBy.ID, f"{self.PKG}:id/loginBtn")
        # 合二为一，便于使用一个测试逻辑判断登录错误
        self.ERRORS = {
            "username": (AppiumBy.ID, f"{self.PKG}:id/nameErrorTV"),
            "password": (AppiumBy.ID, f"{self.PKG}:id/passwordErrorTV")
        }
        # self.ERROR_USERNAME_TIP = (AppiumBy.ID, f"{self.PKG}:id/nameErrorTV")
        # self.ERROR_PASSWORD_TIP = (AppiumBy.ID, f"{self.PKG}:id/passwordErrorTV")

    # def _click(self, locate) -> None:
    #     log.info("等待并且点击：%s", locate)
    #     WebDriverWait(self.driver, self.timeout).until(EC.element_to_be_clickable(
    #         locate
    #     )).click()

    def input_username(self, username):
        """ 输入用户名 """
        # 先点击获得焦点
        self._click(self.USERNAME_INPUT)
        # 找到需要输入文字的元素，因为点击不会把元素进行 return
        el = self.driver.find_element(*self.USERNAME_INPUT)
        el.clear()
        el.send_keys(username)

    def input_password(self, password):
        """ 输入密码 """
        self._click(self.PASSWORD_INPUT)
        el = self.driver.find_element(*self.PASSWORD_INPUT)
        el.clear()
        el.send_keys(password)

    def tap_login(self):
        self._click(self.LOGIN_BUTTON)

    # def is_login_success(self, timeout=None):
    #     """ 等待登录按钮消失，用来判断登录成功 """
    #     # 内部消化异常 return 真正的 True / False
    #     try:
    #         WebDriverWait(self.driver, timeout or self.timeout).until(
    #             EC.invisibility_of_element_located(self.LOGIN_BUTTON)
    #         )
    #         return True
    #     except TimeoutException:
    #         return False

    def get_error(self, field):
        locator = self.ERRORS[field]
        el = WebDriverWait(self.driver, self.timeout).until(
            EC.visibility_of_element_located(locator)
        )
        return el.text

    # def wait_username_error(self):
    #     """ 用户名为空，出现错误提示 """
    #     WebDriverWait(self.driver, self.timeout).until(
    #         EC.visibility_of_element_located(self.ERRORS["username"])
    #     )
    #     return self.driver.find_element(*self.ERRORS["username"]).text
    #
    # def wait_password_error(self):
    #     """ 密码为空，出现错误提示 """
    #     el = WebDriverWait(self.driver, self.timeout).until(
    #         EC.visibility_of_element_located(self.ERRORS["password"])
    #     )
    #     return el.text

# ============ 登录页编写过程中的坑（学习笔记）============
#
# 定位方面：
# 控件命名以 TV 结尾的是 TextView，只负责显示文字，点它不会弹出键盘；
# 真正能输入的是以 ET 结尾的 EditText。写定位前先 dump 一次 UI 树，
# 看清 class 和 resource-id，不要凭名字猜。
#
# resource-id 的格式固定是“包名:id/控件名”。包名本身已经以 .android 结尾，
# 所以直接写 f"{PKG}:id/nameET"，不要再拼一次 .android，
# 否则会变成 com.saucelabs.mydemoapp.android.android:id/nameET，元素一定找不到。
#
# 传参方面：
# _click 的定义只收一个参数，这个参数就是定位元组，所以写 self._click(self.USERNAME_INPUT)。
# find_element 要两个参数（by 和 value），所以要写 find_element(*self.USERNAME_INPUT) 把元组拆开。
# 记法：看目标函数要几个参数，要一个就传元组，要两个就加星号拆包。
# find_element 的第一个参数必须是 AppiumBy.ID 这类常量值，不能传 AppiumBy 类本身。
#
# 输入方面：
# send_keys 是元素的方法，不是 driver 的方法，必须先 find_element 拿到元素再调用。
# _click 只做点击、不返回元素，所以不能写 self._click(...).send_keys(...)，会报 AttributeError。
# 这个 App 的用户名是预填的，输入前必须 clear()，否则会拼成“旧账号+新账号”。
#
# 结构方面：
# 定位不要写两遍，抽成实例属性，改的时候只改一处。
# 这些属性要放在 __init__ 里，因为类体执行时还没有 self.PKG。
# _click 返回的是 None，所以 tap_login 里不要写 return self._click(...)。
# 注释掉的旧方法直接删掉，留着以后容易误改。
#
# 环境方面：
# cmd 和 PowerShell 命令不通用，Select-String 是 PowerShell 的，cmd 里要用 findstr。
# adb 的 --brief 容易抄漏字母，报 Unknown option 时先核对拼写，
# 也可以改用 dumpsys window | findstr mCurrentFocus 看当前页面。
# git push 报 Connection was reset 是网络问题，不是代码问题。
# 先确认本地提交安全，再考虑代理或换网络，不要反复重试。
# 机器上可能同时存在虚拟环境和全局 Python，装依赖时要确认用的是同一个解释器。
#
# 之后还会遇到：
# noReset 为 True 时，App 在后台可能被跳过启动，需要 forceAppLaunch 强制拉起。
# session 级 driver 会保留登录状态，后续用例可能直接进入已登录页面，需要先登出或清数据。
# 启动页有几秒，wait_activity 必须写主界面全名，写成包名通配会过早返回。
