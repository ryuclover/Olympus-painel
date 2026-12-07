from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent
input_path = REPO_ROOT / "docs" / "assets" / "logo.png"
output_path = REPO_ROOT / "apps" / "desktop" / "electron" / "icon.ico"

if input_path.exists():
    img = Image.open(input_path)
    img = img.resize((256, 256), Image.Resampling.LANCZOS)
    img.save(output_path, format="ICO", sizes=[(256, 256)])
    print(f"Icon saved to {output_path}")
else:
    print(f"File {input_path} not found.")
