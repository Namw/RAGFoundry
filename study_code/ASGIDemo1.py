import asyncio


async def background_task(name, seconds):
    print(f"{name}开始执行，需要{seconds}秒")
    await asyncio.sleep(seconds)
    print(f"{name}执行完成")
    return f"{name}的结果"


async def main():
    # 创建任务（立即开始执行，但不阻塞）
    task1 = asyncio.create_task(background_task("任务A", 3))
    task2 = asyncio.create_task(background_task("任务B", 2))

    print("任务已启动，现在可以做其他事情...")

    # 做一些其他工作
    await asyncio.sleep(1)
    print("做了1秒其他工作")

    # 现在等待任务完成
    result1 = await task1
    result2 = await task2

    print(f"结果: {result1}, {result2}")


asyncio.run(main())