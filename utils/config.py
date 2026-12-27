""" 读取配置与测试数据避免硬编码 """

# Python 标准库面向对象路径处理模块
from pathlib import Path
import yaml

# 项目的根目录，本文件绝对路径的上一级的上一级
PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _read_yaml(relative_path):
    """ Y -> d """
    path = PROJECT_ROOT / relative_path
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_config():
    """ read Y return 配置 """
    return _read_yaml("config/config.yaml")


# 待完善
def load_fail_cases():
    """ read Y return cases list """
    data = _read_yaml("data/app_cases.yaml")
    return data["fail_cases"]


def load_success_case():
    data = _read_yaml("data/app_cases.yaml")
    return data["success_case"]
