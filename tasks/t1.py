# -*- coding: utf-8 -*-
# @Time    : 2025/12/23 10:47
# @Author  : yangyuexiong
# @Email   : yang6333yyx@126.com
# @File    : t1.py
# @Software: PyCharm


import asyncio

from core.task_controller import TaskController


async def task_1(n, controller: TaskController):
    """task_1"""

    await controller.wait_if_paused_or_stopped()

    print(f"开始任务: {n}")
    await asyncio.sleep(3)
    print(f"结束任务: {n}")

    return True
