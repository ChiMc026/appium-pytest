# 把任意二进制数据像图文字节流，转成可打印的ASCII字符，便于在只支持文本的通道里传输
import base64
# 处理日期和时间
from datetime import datetime
from pathlib import Path

import pytest
import pytest_html
from appium import webdriver
from appium.options.android import UiAutomator2Options

from utils import config
from utils import logger

cfg = config.load_config()

SCREENSHOT_DIR = Path(__file__).resolve().parent / "screenshots"

log = logger.get_logger("conftest")


def create_driver():
    """ 填写参数表 """
    options = UiAutomator2Options()
    options.platform_name = "Android"
    options.automation_name = "UiAutomator2"
    options.udid = cfg["device"]["udid"]
    options.app_package = cfg["app"]["package"]
    options.app_activity = cfg["app"]["activity"]
    options.app_wait_activity = cfg["app"]["wait_activity"]
    options.no_reset = cfg["app"]["no_reset"]
    # Appium Python 客户端 Option 对象的 method，用于逐个添加键值对形式的启动参数
    options.set_capability("appium:forceAppLaunch", cfg["app"]["force_launch"])
    server = cfg["appium"]["server"]

    log.info("连接 Appium Server: %s", server)
    log.info(
        "设备：%s | App：%s | 启动主页面：%s | 等待页：%s",
        options.udid,
        options.app_package,
        options.app_activity,
        options.app_wait_activity
    )
    # WebDriver 协议被Appium-Python-Client库所实现进行了封装，
    # 在写程序时就可以导入Appium-Python-Client库来完成 WebDriver 协议所支持的操作像
    # 此处是进行实例化
    d = webdriver.Remote(server, options=options)
    log.info("会话建立成功，session_id: %s", d.session_id)

    return d


@pytest.fixture(scope="session")
def driver():
    """ session 级夹具，各条用例共用一个 driver 跑完就 quit """
    log.info("===========测试开始============")
    d = create_driver()
    yield d
    d.quit()
    log.info("===========测试结束============")


def _safe_name(text):
    """ 用例名的特殊字符转成下划线，避免截图文件名非法 """
    return "".join(
        ch if ch.isalnum() or ch in "-_." else "_"
        for ch in text
    )


# Python 提供的钩子函数
@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    # pytest 执行完,把结果送到 yield,从 yield 处继续跑
    # yield 所返回的值是一个 Result 类实例，是一个结果容器，专门用来包裹钩子调用的返回值或异常信息
    # outcome = yield
    # 新式 yield 直接 return 报告对象
    report = yield
    # report = outcome.get_result()

    if report.when != "call" or not report.failed:
        return report

    # item.funcargs 是一个字典含有 fixture 传过来的所有参数
    # 截图这个动作必须依靠 driver 才能完成：d.save_screenshotpath()
    d = item.funcargs.get("driver")
    if d is None:
        return report

    try:
        SCREENSHOT_DIR.mkdir(exist_ok=True)
        shot_name = f"失败_{_safe_name(item.name)}_{datetime.now():%Y%m%d_%H%M%S}.PNG"
        shot_path = SCREENSHOT_DIR / shot_name

        # 不仅存磁盘，还要将 base64 塞进自包含 HTML 报告
        b64 = d.get_screenshot_as_base64()
        # b64 转二进制,然后写入文件
        shot_path.write_bytes(base64.b64decode(b64))

        # 取出 report 对象上的 extras 属性，可以理解为附件
        report.extras = getattr(report, "extras", [])
        report.extras.append(pytest_html.extras.png(b64, "失败截图"))
        log.error("用例失败：%s | 截图：%s", item.nodeid, shot_path)
    except Exception as e:
        log.error("失败截图生成异常：%s", e)

    return report
