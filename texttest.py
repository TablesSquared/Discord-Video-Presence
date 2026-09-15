import time
from pypresence import Presence

CLIENT_ID="1549416655522627644"
GITHUB_RAW_BASE="https://raw.githubusercontent.com/TablesSquared/test/main/frames/badapple2"

rpc=Presence(CLIENT_ID)
rpc.connect()

count=0

try:
    while True:
        rpc.update(
            details="Counter Test",
            state="Testing large_text",
            large_text="frame"+str(count),
            large_image=f"{GITHUB_RAW_BASE}/frame_000.png"
        )
        print(count)
        count+=1
        time.sleep(3)
except KeyboardInterrupt:
    rpc.close()