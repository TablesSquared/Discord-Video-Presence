import os
import time
import cv2
from pypresence import Presence

CLIENT_ID="1549416655522627644"
GITHUB_RAW_BASE="https://raw.githubusercontent.com/TablesSquared/test/main/frames/badapple2"
FRAME_DIR="frames/badapple2"

WIDTH=20
HEIGHT=6
THRESHOLD=128

BLACK_CHAR="░"
WHITE_CHAR="█"

rpc=Presence(CLIENT_ID)
rpc.connect()

count=0

try:
    while True:
        frame=f"frame_{count:03d}"
        path=os.path.join(FRAME_DIR,f"{frame}.png")

        image=cv2.imread(path,cv2.IMREAD_GRAYSCALE)
        image=cv2.resize(image,(WIDTH,HEIGHT),interpolation=cv2.INTER_AREA)

        rows=[]

        for row in image:
            rows.append("".join(
                BLACK_CHAR if pixel<THRESHOLD else WHITE_CHAR
                for pixel in row
            ))

        ascii_frame="\n".join(rows)

        rpc.update(
            details="ASCII Test",
            state=frame,
            large_text=ascii_frame,
            large_image=f"{GITHUB_RAW_BASE}/{frame}.png"
        )

        print(f"Showing {frame}")
        count=(count+1)%150
        time.sleep(1)

except KeyboardInterrupt:
    rpc.close()