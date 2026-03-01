from PIL import Image
import os

def convert():
    img_path = "nexus.png"
    ico_path = "nexus.ico"
    
    if not os.path.exists(img_path):
        print(f"Error: {img_path} not found.")
        return
        
    print(f"Converting {img_path} to {ico_path}...")
    img = Image.open(img_path)
    # Standard sizes for Windows ICO
    icon_sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    img.save(ico_path, sizes=icon_sizes)
    print("Done!")

if __name__ == "__main__":
    try:
        convert()
    except Exception as e:
        print(f"Failed to convert icon: {e}")
