import asyncio, time

async def add(a,b):
    print("add started")
    await asyncio.sleep(2)
    print(a+b)
    print("add ended")

async def sub(a,b):
    print("sub started")
    #time.sleep(2)
    await asyncio.sleep(1)
    print(a-b)
    print("sub ended")

async def div(a,b):
    print("div started")
    #time.sleep(2)
    await asyncio.sleep(1)
    print(a/b)
    print("div ended")

async def main():
    #await add(1,2)
    #await sub(1,2)

    task1 = asyncio.create_task(add(1,2))
    task2 = asyncio.create_task(sub(1,2))
    task3 = asyncio.create_task(div(1,2))

    #await task1
    #await task2
    #await task3

    task_list = [task1,task2,task3]

    #await asyncio.gather(task1,task2,task3)
    #await asyncio.gather(add(1,2),sub(1,2),div(1,2))
    await asyncio.gather(*task_list)
    

asyncio.run(main())

