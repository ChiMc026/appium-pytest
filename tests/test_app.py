""" 用例层，只写测试步骤和断言，不动定位表达式 """
import pytest

from utils.config import load_fail_cases
from utils.config import load_success_case
from utils.logger import get_logger
from pages.home_page import HomePage
from pages.login_page import LoginPage
from pages.products_page import ProductsPage

log = get_logger("test_app")

_fail_cases = load_fail_cases()
_success_case = load_success_case()
# 列表推导式，从 _cases 里面每一个字典 c，去出 username、password 拼成一个元组，最后得到一个元组列表
_test_fail_data = [(c["username"], c["password"], c["expected"]) for c in _fail_cases]
_test_success_data = [(c["username"], c["password"], c["expected"]) for c in _success_case]


# cases 形参，用来接收 _fail_cases 的一条列表项，跑一次接收一条
# 其实就是原来的 username, password, expected 整合一起的
@pytest.mark.parametrize("cases", _fail_cases,
                         ids=["empty_username", "empty_password"])
def test_login_fail(driver, cases):
    log.info("开始登录失败用例，%s", cases)
    page_home = HomePage(driver)
    page_home.tap_menu()
    page_home.tap_log_in()

    page_login = LoginPage(driver)
    page_login.input_username(cases["username"])
    page_login.input_password(cases["password"])
    page_login.tap_login()
    error = page_login.get_error(cases["field"])
    assert cases["expected"] in error, f"期望包含{cases["expected"]},实际提示：{error}"


@pytest.mark.parametrize("username, password, expected", _test_success_data,
                         ids=["valid_login"])
def test_login_success(driver, username, password, expected):

    log.info("开始登录成功用例，username:%s, password:%s, expected:%s", username
             , password, expected)

    page_home = HomePage(driver)
    page_home.tap_menu()
    page_home.tap_log_in()

    page_login = LoginPage(driver)
    page_login.input_username(username)
    page_login.input_password(password)
    page_login.tap_login()

    page_products = ProductsPage(driver)
    actual = page_products.is_login_success(timeout=2)

    # actual = page_login.is_login_success(timeout=2 if not expected else None)

    log.info("断言：实际：%s == 期望：%s", actual, expected)
    assert actual == expected

    # ============ 搭建登录自动化过程中踩过的坑（学习笔记）============
    #
    # 一、环境与运行
    # pytest.ini 里的参数必须写双横线：--reruns 1，写成 -reruns 会被解析成 -r eruns，
    # 剩下的 1 被当成文件路径，报 file or directory not found: 1。
    # testpaths 要写真实的目录名（tests），写成 test 会 collected 0 items。
    # 必须在项目根目录执行 pytest：跑到哪个目录，就从哪个目录往下找用例。
    # 在用户主目录下跑过一次，pytest 把整个磁盘上的 test 文件全收集了，五万多条，
    # 还触发 python.exe 崩溃；在 tests/ 里跑，相对路径的报告又会生成到 tests/reports/。
    # 机器上可能装了多个 Python 环境，PyCharm 默认选的虚拟环境不一定齐全，
    # 缺插件时报 unrecognized arguments，先确认解释器里有没有 pytest-html、rerunfailures。
    # PowerShell 里敲 appium 会匹配到 npm 生成的无扩展名 Unix 脚本，报
    # “文件名、目录名或卷标语法不正确”，要用 appium.cmd；Appium server 没启动时，
    # 跑用例报 WinError 10061 目标计算机积极拒绝，先确认 4723 端口有没有监听。
    #
    # 二、配置与数据
    # YAML 的键名区分大小写，代码里写 cfg["app"]["activity"]，YAML 里就必须是 activity，
    # 写成 Activity 会 KeyError；appium 同理。统一用小写加下划线最省事。
    # _read_yaml 的参数只能是文件路径，键名要在读完之后用 data["键名"] 取。
    # 写成 data/app_cases.yaml/fail_cases 会把 yaml 文件当成文件夹去找，报 FileNotFoundError。
    # YAML 里的布尔值要写 true/false，写成字符串 "true" 和 Python 的 True 比较永远不相等。
    # 参数化的 ids 和 YAML 顺序是绑死的，以后往数据里加用例要同步改 ids，否则数量对不上直接报错。
    #
    # 三、元素定位与调用
    # 控件 id 以 TV 结尾一般是 TextView，只显示文字不能输入；能输入的是 ET 结尾的 EditText，
    # 写定位前先 dump 一次 UI 树看 class，不要凭名字猜。
    # resource-id 的格式是“包名:id/控件名”，包名本身已经带 .android 结尾，
    # 再拼一次会变成 ...android.android:id/xxx，元素永远找不到。
    # find_element 第一个参数要传 AppiumBy.ID 这类常量值，不能传 AppiumBy 类本身。
    # send_keys 是元素的方法，必须先 find_element 拿到元素；_click 返回 None，
    # 所以不能写 self._click(...).send_keys(...)，会报 AttributeError。
    # 星号解包取决于目标函数的参数个数：_click 要一个定位元组，所以传 self.LOCATOR；
    # find_element 要 by 和 value 两个参数，所以传 *self.LOCATOR；
    # EC.visibility_of_element_located 又只要一个元组，所以不能加星号。
    # 传之前先看函数定义，不要凭记忆。
    # 输入前要 clear()，App 会预填账号，不清会拼成“旧账号+新账号”。
    # 定位常量要抽成实例属性放在 __init__ 里，因为类体执行时还没有 self.PKG；
    # 同一个定位不要在方法里重复拼两次，改一处会漏另一处。
    # 定位（元组）和元素（WebElement）是两回事，定位上没有 .text，
    # 必须先 find_element 或 WebDriverWait 拿到元素，才能取文字。
    #
    # 四、测试设计
    # 断言里不要用 or 去“试两个可能”：or 只判断真假，接不住异常，
    # 第一个函数超时抛异常就直接中断了。要两种都试，只能用 find_elements 判断存在性，
    # 或者用字段名精确指定该看哪个元素的提示。
    # 定位器和提示文字不能比较，定位器是用来找元素的，文字是从元素上取的。
    # in 的优先级高于 or，assert A() or B in (C or D) 的实际语义是 A 为真就通过，
    # 后面的比较等于白写，写之前先想清楚括号。
    # 列表只能用数字下标，用字符串下标会报 list indices must be integers；
    # 整条用例当字典传时，函数里拿到的是其中一条，不是整个列表。
    # parametrize 左边写的字符串就是参数名，函数参数必须一字不差；
    # 写一个 case 表示每条数据整个传进来，自己用 case["字段"] 取。
    # 参数化的前提是“判断逻辑相同，只有数据不同”：
    # 登录成功看商品页出现，登录失败看错误提示，这是两种判断，必须拆成两个测试函数；
    # 而失败里“用户名空”和“密码空”判断方式相同，只是看哪个框，这属于数据，用 field 区分即可。
    # 负向用例要断言“发生了什么”（对应字段出现了期望的提示），
    # 而不只是断言“什么没发生”（商品页没出现），否则 App 崩溃、白屏也会被判成通过。
    # 正向用例的超时不要压得太短，2 秒对登录跳转太紧，会造成偶发失败；
    # 偶发失败被 --reruns 掩盖后，用例看起来是绿的，但你讲不清它到底验证了什么。
    # 用例层只调页面方法，不直接访问 TITLE、USERNAME_INPUT 这类定位属性，
    # 否则页面一改版，还要回头改用例，POM 就白做了。
