import asyncio
import websockets


async def test_websocket():
    url = "ws://127.0.0.1:8000/ws/alerts"

    print("Connecting to WebSocket...")

    async with websockets.connect(url) as websocket:
        print("Connected successfully! Waiting for alerts...")

        while True:
            message = await websocket.recv()
            print("\nNew alert received:")
            print(message)


asyncio.run(test_websocket())