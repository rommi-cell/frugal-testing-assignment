import asyncio
import json
import random

import websockets

HOST = "localhost"
PORT = 8765
SEND_INTERVAL_SECONDS = 0.5


async def stream_prices(websocket):
    price = 100.0
    while True:
        price += random.uniform(-1.5, 1.5)
        message = json.dumps({"type": "tick", "price": round(price, 2)})
        await websocket.send(message)
        await asyncio.sleep(SEND_INTERVAL_SECONDS)


async def main():
    async with websockets.serve(stream_prices, HOST, PORT):
        print(f"WebSocket server running on ws://{HOST}:{PORT}")
        await asyncio.Future()  # run forever


if __name__ == "__main__":
    asyncio.run(main())