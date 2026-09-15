import os
import cv2

INPUT_DIR="frames/badapple2"
OUTPUT_DIR="ascii/badapple2"
WIDTH=20
HEIGHT=6
THRESHOLD=128

os.makedirs(OUTPUT_DIR,exist_ok=True)

for filename in sorted(os.listdir(INPUT_DIR)):
    if not filename.endswith(".png"):
        continue

    image=cv2.imread(
        os.path.join(INPUT_DIR,filename),
        cv2.IMREAD_GRAYSCALE
    )
    image=cv2.resize(image,(WIDTH,HEIGHT),interpolation=cv2.INTER_AREA)

    rows=[]

    for row in image:
        rows.append("".join("#" if pixel<THRESHOLD else "0" for pixel in row))

    ascii_frame="\n".join(rows)

    with open(
        os.path.join(OUTPUT_DIR,filename.replace(".png",".txt")),
        "w",
        encoding="ascii"
    ) as f:
        f.write(ascii_frame)

    print(filename,len(ascii_frame))

print("Done.")