import asyncio
import websockets
import json

# Configuration
USER_ID = "1"  
WS_URL = f"ws://localhost:8000/ws/{USER_ID}"
CONCURRENT_CLIENTS = 10  # Number of parallel connections

async def listen_to_notifications(client_id):
    """
    Simulates a single WebSocket client listening for notifications.
    """
    try:
        async with websockets.connect(WS_URL) as websocket:
            print(f"✅ Client {client_id}: Connected!")
            while True:
                message = await websocket.recv()
                data = json.loads(message)

                # Printing only a summary to avoid flooding your console
                print(f" Client {client_id} received: {data}")
    except Exception as e:
        print(f" Client {client_id} connection error: {e}")

async def run_load_test():
    
    tasks = []
    for i in range(CONCURRENT_CLIENTS):
        # Create a task for each client
        tasks.append(asyncio.create_task(listen_to_notifications(i)))
        
        # Stagger the connections slightly (10ms) to avoid overwhelming the server handshake
        if i % 50 == 0:
            await asyncio.sleep(0.1)
            print(f"Sent {i} connection requests...")

    await asyncio.gather(*tasks)

if __name__ == "__main__":
    try:
        asyncio.run(run_load_test())
    except KeyboardInterrupt:
        print(" Load test stopped by user.")
