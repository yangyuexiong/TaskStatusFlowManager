# -*- coding: utf-8 -*-
# @Time    : 2025/12/23 10:39
# @Author  : yangyuexiong
# @Email   : yang6333yyx@126.com
# @File    : resume_tasks.py
# @Software: PyCharm

import os, sys

sys.path.append(os.path.abspath(os.path.join(os.getcwd(), "..")))

import asyncio

from core.redis_listener import create_redis, gen_channel, TaskStatusEnum


async def test_resume_tasks(channel: str, task_status: TaskStatusEnum):
    """测试恢复任务"""

    redis_conn = await create_redis()
    await redis_conn.publish(channel, task_status.value)


if __name__ == '__main__':
    get_channel = gen_channel("123")
    asyncio.run(test_resume_tasks(get_channel, TaskStatusEnum.RESUME))
