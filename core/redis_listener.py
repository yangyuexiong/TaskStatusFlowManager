# -*- coding: utf-8 -*-
# @Time    : 2025/12/23 10:25
# @Author  : yangyuexiong
# @Email   : yang6333yyx@126.com
# @File    : redis_listener.py
# @Software: PyCharm

from enum import Enum

from loguru import logger
from redis.asyncio import Redis

REDIS_PWD = "123456"
REDIS_HOST = "localhost"
REDIS_PORT = 6379
REDIS_DB = 0
DECODE_RESPONSES = True
REDIS_URL = f"redis://:{REDIS_PWD}@{REDIS_HOST}:{REDIS_PORT}/{REDIS_DB}?decode_responses={DECODE_RESPONSES}"


async def create_redis():
    """创建Redis连接实例"""

    return Redis.from_url(REDIS_URL)


class TaskStatusEnum(str, Enum):
    """
    任务状态

    - NOT_STARTED: 未开始
    - IN_PROGRESS: 进行中
    - COMPLETED: 已完成
    - PAUSED: 暂停
    - RESUME: 恢复
    - STOPPED: 终止
    - ERROR: 异常
    """
    NOT_STARTED = "NOT_STARTED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    PAUSED = "PAUSED"
    RESUME = "RESUME"
    STOPPED = "STOPPED"
    ERROR = "ERROR"


def gen_channel(task_id: str) -> str:
    """构建任务状态频道"""

    res = f"task:{task_id}"
    return res


async def redis_listener(controller, redis_conn, task_id: str):
    """
    Redis Listener
    :param controller: TaskController实例
    :param redis_conn: Redis实例
    :param task_id: 任务ID
    :return:
    """

    channel = gen_channel(task_id)

    pubsub = redis_conn.pubsub()
    await pubsub.subscribe(channel)
    logger.info(f"[Listener] 订阅 {channel} channel")

    await redis_conn.publish(channel, TaskStatusEnum.PAUSED.value)
    logger.info("模拟暂停")

    async for msg in pubsub.listen():
        logger.info(f"[msg] {msg}")
        if msg['type'] != 'message':
            continue
        data = msg['data']
        if isinstance(data, bytes):
            data = data.decode()
        logger.info(f"[Listener] 收到消息: {data}")
        if data == TaskStatusEnum.PAUSED.value:
            controller.pause()
        elif data == TaskStatusEnum.RESUME.value:
            controller.resume()
        elif data == TaskStatusEnum.STOPPED.value:
            controller.stop()
            break
        else:
            pass
