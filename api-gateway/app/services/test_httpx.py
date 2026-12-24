import asyncio
import httpx


async def main():

    async with httpx.AsyncClient() as client:

        response = await client.get(
            "https://httpbin.org/get"
        )

        print("Status:", response.status_code)

        print("Response:", response.json())


asyncio.run(main())