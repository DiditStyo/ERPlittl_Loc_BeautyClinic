import importlib
import pathlib

root = pathlib.Path(r"C:\Users\didit\OneDrive\Desktop\Latihan py\MYisengproject\BBideal\V5")
for f in sorted((root / "app").glob("*.py")):
    name = "app." + f.stem
    try:
        importlib.import_module(name)
        print("OK ", name)
    except Exception as e:
        print("FAIL", name, type(e).__name__, str(e))
