import logging
import time

import anthropic
from anthropic import RateLimitError

logger = logging.getLogger(__name__)

RETRY_WAIT_TIMES = [60, 120, 180]
MAX_RETRIES = len(RETRY_WAIT_TIMES)


def create_message_with_retry(
    client: anthropic.Anthropic,
    **kwargs,
) -> anthropic.types.Message:
    """
    anthropic.Anthropic.messages.create を呼び出し、
    RateLimitError (429) 発生時に指数バックオフでリトライする。

    Args:
        client: anthropic.Anthropic インスタンス
        **kwargs: messages.create に渡す引数

    Returns:
        anthropic.types.Message

    Raises:
        RateLimitError: 最大リトライ回数を超えた場合
        anthropic.APIError: その他の API エラー
    """
    last_error: RateLimitError | None = None

    for attempt in range(MAX_RETRIES + 1):
        try:
            response = client.messages.create(**kwargs)
            if attempt > 0:
                logger.info("リクエスト成功 (試行回数: %d/%d)", attempt + 1, MAX_RETRIES + 1)
            return response
        except RateLimitError as e:
            last_error = e
            if attempt >= MAX_RETRIES:
                logger.error(
                    "最大リトライ回数 (%d回) に達しました。リクエストを中断します。",
                    MAX_RETRIES,
                )
                raise

            wait_seconds = RETRY_WAIT_TIMES[attempt]
            logger.warning(
                "RateLimitError が発生しました。%d秒後にリトライします。"
                " (リトライ %d/%d回目)",
                wait_seconds,
                attempt + 1,
                MAX_RETRIES,
            )
            time.sleep(wait_seconds)

    # ここには到達しないが型チェックのために記載
    raise last_error  # type: ignore[misc]
