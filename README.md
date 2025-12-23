# TaskStatusFlowManager

1. 任务状态流管理器，任务暂停，恢复，终止，重启...
    - 适用于web接口交互操作状态
    - 适用于celery异步任务
2. 任务状态控制器的实现原理
   TaskController 和 redis_listener 是一个经典的基于 Redis Pub/Sub 的异步任务控制模式：

    - redis_listener:
        - 它通过 pubsub.listen() 阻塞地等待 Redis 频道 (如例子`channel`) 上的消息。
        - 当收到 PAUSED 消息时，它调用 controller.pause() -> self.pause_event.clear()。
        - 当收到 RESUME 消息时，它调用 controller.resume() -> self.pause_event.set()。
        - 当收到 STOPPED 消息时，它调用 controller.stop() -> self.stop_event.set() 和 task.cancel()。

    - TaskController.wait_if_paused_or_stopped:
        - 这是所有业务协程（在任务如例子`task_1`内部）必须调用的关键点。
        - await self.pause_event.wait(): 如果 Event 被 clear()（暂停），协程将在这里阻塞（挂起），释放 CPU，实现暂停。如果 Event 被 set()（恢复），协程立即通过。
        - if self.stop_event.is_set(): raise asyncio.CancelledError: 检查停止标志，如果被设置，则立即抛出异常，触发协程的退出逻辑。

### 项目依赖

```shell
# 安装Python3.12
# 安装uv
pip install uv

# 安装项目依赖
uv sync
```

### 执行启动任务

- 使用测试代码，使得启动后马上触发暂停，如图，启动后任务不会被执行
- 结合业务后，注释它

```shell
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
    
    # 测试代码 ------>
    await redis_conn.publish(channel, TaskStatusEnum.PAUSED.value)
    logger.info("模拟暂停")
    # 测试代码 <------
  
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
```

```shell
uv run test_execute.py
```

```python
# test_execute.py -> 模拟一个耗时任务，10并发
async def task_1(n, controller: TaskController):
    """task_1"""

    await controller.wait_if_paused_or_stopped()

    print(f"开始任务: {n}")
    await asyncio.sleep(3)
    print(f"结束任务: {n}")

    return True
```

![图一](./docs/p1.png)

- 等待片刻，确认上述代码没被执行，开启另一个终端，执行恢复任务的测代码，任务被执行，如图

```shell
uv run resume_tasks.py
```

![图二](./docs/p2.png)