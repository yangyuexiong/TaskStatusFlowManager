# -*- coding: utf-8 -*-
# @Time    : 2025/12/23 10:49
# @Author  : yangyuexiong
# @Email   : yang6333yyx@126.com
# @File    : test_execute.py
# @Software: PyCharm

import os, sys

sys.path.append(os.path.abspath(os.path.join(os.getcwd(), "..")))

import asyncio

from loguru import logger

from tasks.t1 import task_1
from core.task_controller import TaskController
from core.redis_listener import create_redis, redis_listener


async def main():
    """Main"""

    # 启动监听器
    _redis = await create_redis()
    controller = TaskController()
    listener_task = asyncio.create_task(redis_listener(controller, _redis, "123"))
    controller.register_task(listener_task)
    logger.info("已启动 Redis 监听器任务。")

    # 等待一小段时间，确保监听器有时间完成订阅操作
    await asyncio.sleep(0.5)

    # 创建20个耗时协程任务
    task_list = []
    for idx in range(1, 11):
        new_task = asyncio.create_task(task_1(idx, controller))
        task_list.append(new_task)
        controller.register_task(new_task)

    # 并发执行
    task_result = await asyncio.gather(*task_list)
    for tr in task_result:
        print(tr)


if __name__ == '__main__':
    asyncio.run(main())
