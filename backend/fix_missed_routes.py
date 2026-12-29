import glob
import re
import os

routes_dir = "E:/Antigravity/my-first-project/dukaanboost-ai/backend/app/api/routes"

for file in glob.glob(routes_dir + "/*.py"):
    if file.endswith("__init__.py") or file.endswith("health.py"):
        continue
    
    with open(file, "r") as f:
        content = f.read()

    # Find def statements and inject business_id if missing
    def replacer(match):
        sig = match.group(0)
        if "business_id: str = Depends(get_current_business)" not in sig and ("Depends(" in sig or "Payload" in sig or "Request" in sig):
            # Insert after the first parenthesis
            return sig.replace("(", "(business_id: str = Depends(get_current_business), ", 1)
        return sig

    content = re.sub(r"def \w+\(.*?\)[\s\S]*?:", replacer, content)
    
    with open(file, "w") as f:
        f.write(content)

print("Missed routes patched")
