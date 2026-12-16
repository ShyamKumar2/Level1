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

async def main():
    #await add(1,2)
    #await sub(1,2)

    task1 = asyncio.create_task(add(1,2))
    task2 = asyncio.create_task(sub(1,2))

    await task1
    await task2

asyncio.run(main())

