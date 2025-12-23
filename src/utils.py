"""
Utility Module

共通ユーティリティ関数
"""

import time
import logging
from typing import Callable, Any
from functools import wraps

logger = logging.getLogger(__name__)


def execute_with_retry(
    func: Callable,
    max_retries: int = 3,
    retry_delay: float = 5.0,
    *args,
    **kwargs
) -> Any:
    """
    リトライ機構付き関数実行

    Args:
        func: 実行する関数
        max_retries: 最大リトライ回数
        retry_delay: リトライ間隔 [秒]
        *args: 関数の引数
        **kwargs: 関数のキーワード引数

    Returns:
        関数の戻り値

    Raises:
        最後のリトライで発生した例外
    """
    for attempt in range(max_retries):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            if attempt == max_retries - 1:
                logger.error(f"Max retries ({max_retries}) reached. Last error: {e}")
                raise
            logger.warning(f"Retry {attempt + 1}/{max_retries}: {e}")
            time.sleep(retry_delay)


def retry_on_failure(max_retries: int = 3, retry_delay: float = 5.0):
    """
    リトライデコレーター

    使用例:
        @retry_on_failure(max_retries=3, retry_delay=2.0)
        def my_function():
            # 処理
            pass

    Args:
        max_retries: 最大リトライ回数
        retry_delay: リトライ間隔 [秒]
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            return execute_with_retry(
                func,
                max_retries=max_retries,
                retry_delay=retry_delay,
                *args,
                **kwargs
            )
        return wrapper
    return decorator


def validate_case_config(case: dict) -> bool:
    """
    ケース設定の妥当性を検証

    Args:
        case: ケース設定

    Returns:
        bool: 妥当性
    """
    required_fields = [
        'case_id',
        'inverter_bus',
        'inverter_P',
        'inverter_Q',
        'fault_location',
        'fault_time',
        'simulation_time'
    ]

    for field in required_fields:
        if field not in case:
            logger.error(f"Missing required field: {field}")
            return False

    # 数値チェック
    if case['inverter_P'] < 0 or case['inverter_Q'] < 0:
        logger.error("Inverter power values must be non-negative")
        return False

    if case['fault_time'] < 0 or case['simulation_time'] < 0:
        logger.error("Time values must be non-negative")
        return False

    if case['fault_time'] >= case['simulation_time']:
        logger.error("fault_time must be less than simulation_time")
        return False

    return True


def format_duration(seconds: float) -> str:
    """
    秒数を読みやすい形式に変換

    Args:
        seconds: 秒数

    Returns:
        str: フォーマット済み文字列 (例: "1h 23m 45s")
    """
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)

    parts = []
    if hours > 0:
        parts.append(f"{hours}h")
    if minutes > 0:
        parts.append(f"{minutes}m")
    parts.append(f"{secs}s")

    return " ".join(parts)


class Timer:
    """実行時間計測用コンテキストマネージャー"""

    def __init__(self, name: str = "Operation"):
        """
        初期化

        Args:
            name: 操作名
        """
        self.name = name
        self.start_time = None
        self.end_time = None

    def __enter__(self):
        """コンテキスト開始"""
        self.start_time = time.time()
        logger.info(f"{self.name} started")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """コンテキスト終了"""
        self.end_time = time.time()
        duration = self.end_time - self.start_time

        if exc_type is None:
            logger.info(f"{self.name} completed in {format_duration(duration)}")
        else:
            logger.error(f"{self.name} failed after {format_duration(duration)}")

    @property
    def elapsed(self) -> float:
        """経過時間を取得"""
        if self.start_time is None:
            return 0.0
        end = self.end_time if self.end_time else time.time()
        return end - self.start_time
