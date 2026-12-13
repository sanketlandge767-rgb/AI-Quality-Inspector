"""Creates synthetic test images in samples/."""
import os
import cv2
import numpy as np

os.makedirs("samples", exist_ok=True)
rng = np.random.default_rng(1)


def plate():
    img = np.full((480, 640, 3), 30, np.uint8)
    cv2.rectangle(img, (70, 60), (570, 420), (170, 170, 170), -1)
    return np.clip(img + rng.normal(0, 3, img.shape), 0, 255).astype(np.uint8)


good = plate()
scratch = plate(); cv2.line(scratch, (180, 150), (430, 300), (60, 60, 60), 4)
crack = plate(); cv2.polylines(crack, [np.array([[200, 100], [260, 190], [240, 250], [330, 370]])], False, (50, 50, 50), 3)
stain = plate(); cv2.circle(stain, (360, 230), 18, (80, 80, 80), -1)
for name, img in [("good", good), ("scratch", scratch), ("crack", crack), ("stain", stain)]:
    cv2.imwrite(f"samples/{name}.png", img)
print("Created 4 images in samples/")
