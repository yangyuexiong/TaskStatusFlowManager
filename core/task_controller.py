# -*- coding: utf-8 -*-
# @Time    : 2025/12/23 10:35
# @Author  : yangyuexiong
# @Email   : yang6333yyx@126.com
# @File    : task_controller.py
# @Software: PyCharm

import asyncio
from typing import List

from loguru import logger


class TaskController:
    def __init__(self):
        self.pause_event = asyncio.Event()
        self.pause_event.set()
        self.stop_event = asyncio.Event()
        self.stop_event.clear()
        self.tasks: List[asyncio.Task] = []

    async def wait_if_paused_or_stopped(self):
        if self.stop_event.is_set():
            raise asyncio.CancelledError("任务被全局停止")
        await self.pause_event.wait()

    def register_task(self, task: asyncio.Task):
        self.tasks.append(task)

    def pause(self):
        logger.info("[Controller] 全局暂停")
        self.pause_event.clear()

    def resume(self):
        logger.info("[Controller] 全局恢复")
        self.pause_event.set()

    def stop(self):
        logger.info("[Controller] 全局停止")
        self.stop_event.set()
        for t in self.tasks:
            if not t.done():
                t.cancel()
