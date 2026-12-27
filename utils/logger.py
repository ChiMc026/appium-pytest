""" 统一的日志工具，整个项目共用一个日志器，每次运行写一个日志文件 """

# Python 标准库的日志模块
import logging
from datetime import datetime
from pathlib import Path

# __file__ logger.py的路径可能是相对路径
# Path 把普通字符串变成一个带 method 的对象，然后才能调用 r、p、/
LOG_DIR = Path(__file__).resolve().parent.parent / "logs"
# 生成带时间戳的日志文件名，每次跑测试都会产生一个独立的日志文件，不会相互覆盖
# 取当前时间后格式化时间，拼成文件名，拼成完整路径
LOG_FILE = LOG_DIR / f"test_{datetime.now():%Y%m%d_%H%M%S}.log"


def _create_log():
    # Path method
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    # 生成日志器名称以作区分
    logger = logging.getLogger("appium_demo")
    logger.setLevel(logging.INFO)

    # handlers 日志输出渠道，有初始化过
    if logger.handlers:
        return logger
    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s - %(message)s", "%H:%M:%S"
    )

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(logging.INFO)

    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setFormatter(formatter)
    file_handler.setLevel(logging.INFO)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger


def get_logger(name):
    _create_log()
    return logging.getLogger(f"appium_demo.{name}")
