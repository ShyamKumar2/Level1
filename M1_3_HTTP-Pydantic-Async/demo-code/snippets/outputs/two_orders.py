import asyncio
import httpx

async def main():
    async with httpx.AsyncClient(base_url="http://127.0.0.1:8765") as client:
        a, b = await asyncio.gather(client.get("/orders/A1001"), client.get("/orders/A1002"))
        print(a.json()["status"], b.json()["status"])

if __name__ == "__main__":
    asyncio.run(main())
