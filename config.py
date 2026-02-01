"""
统一的配置管理模块

使用方法:
    from config import get_api_key

    dashscope_key = get_api_key("DASHSCOPE_API_KEY")
    openai_key = get_api_key("OPENAI_API_KEY")

环境变量优先级:
    1. 系统环境变量（最高优先级）
    2. .env 文件中的配置
    3. 默认值（如果提供）
"""

import os
from pathlib import Path
from typing import Optional

# 尝试导入 python-dotenv
try:
    from dotenv import load_dotenv
    DOTENV_AVAILABLE = True
except ImportError:
    DOTENV_AVAILABLE = False
    print("警告: python-dotenv 未安装。请运行: pip install python-dotenv")

# 加载 .env 文件
if DOTENV_AVAILABLE:
    # 获取项目根目录
    ROOT_DIR = Path(__file__).parent
    ENV_FILE = ROOT_DIR / ".env"

    if ENV_FILE.exists():
        load_dotenv(ENV_FILE)
        print(f"✓ 已加载配置文件: {ENV_FILE}")
    else:
        print(f"警告: .env 文件不存在: {ENV_FILE}")


def get_api_key(key_name: str, default: Optional[str] = None) -> str:
    """
    获取 API Key

    Args:
        key_name: 环境变量名称，如 "DASHSCOPE_API_KEY"
        default: 默认值（可选）

    Returns:
        API Key 字符串

    Raises:
        ValueError: 如果未找到 API Key 且没有提供默认值
    """
    value = os.getenv(key_name, default)

    if value is None:
        raise ValueError(
            f"未找到环境变量 '{key_name}'。\n"
            f"请确保:\n"
            f"  1. .env 文件存在且包含 {key_name}=your_key\n"
            f"  2. 或者设置系统环境变量: export {key_name}=your_key"
        )

    return value


def get_config(key_name: str, default: Optional[str] = None) -> Optional[str]:
    """
    获取配置项（通用）

    Args:
        key_name: 配置项名称
        default: 默认值

    Returns:
        配置值或默认值
    """
    return os.getenv(key_name, default)


# 预定义的常用配置
class Config:
    """配置类，提供属性访问方式"""

    @property
    def dashscope_api_key(self) -> str:
        """DashScope API Key"""
        return get_api_key("DASHSCOPE_API_KEY")

    @property
    def openai_api_key(self) -> str:
        """OpenAI API Key"""
        return get_api_key("OPENAI_API_KEY")

    @property
    def dashscope_base_url(self) -> str:
        """DashScope Base URL"""
        return get_config(
            "DASHSCOPE_BASE_URL",
            "https://dashscope.aliyuncs.com/compatible-mode/v1"
        )


# 创建全局配置实例
config = Config()


if __name__ == "__main__":
    # 测试配置加载
    print("\n=== 配置测试 ===")
    try:
        print(f"DASHSCOPE_API_KEY: {config.dashscope_api_key[:20]}...")
        print(f"OPENAI_API_KEY: {config.openai_api_key[:20]}...")
        print(f"DASHSCOPE_BASE_URL: {config.dashscope_base_url}")
        print("\n✓ 配置加载成功!")
    except ValueError as e:
        print(f"\n✗ 配置加载失败: {e}")
