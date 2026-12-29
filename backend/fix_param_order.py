import glob
import re
import os

routes_dir = "E:/Antigravity/my-first-project/dukaanboost-ai/backend/app/api/routes"

for file in glob.glob(routes_dir + "/*.py"):
    if file.endswith("__init__.py") or file.endswith("health.py"):
        continue
    
    with open(file, "r") as f:
        content = f.read()

    # We want to move "business_id: str = Depends(get_current_business), " 
    # from the start of the param list to the end.
    
    # First, let's remove it wherever it is.
    content = content.replace("(business_id: str = Depends(get_current_business), ", "(")
    content = content.replace(" business_id: str = Depends(get_current_business),", "")
    content = content.replace(" business_id: str = Depends(get_current_business)", "")

    # Now we inject it correctly at the END of the parameter list.
    def replacer(match):
        sig = match.group(0)
        # Check if it's an endpoint
        if "@router" not in content[:match.start()]:
            # Rough check, but actually we can just add it to all routes that have Depends or payload
            pass

        if "Depends" in sig or "payload:" in sig or "req:" in sig or "product_id:" in sig or "scenario_id:" in sig or "period:" in sig:
            # find the closing paren before '->' or ':'
            # The regex matched `def \w+\(.*?\)`
            if sig.endswith("):"):
                return sig[:-2] + ", business_id: str = Depends(get_current_business)):"
            elif "):" in sig:
                return sig.replace("):", ", business_id: str = Depends(get_current_business)):")
            else:
                # maybe it's `) -> something:`
                return sig.replace(")", ", business_id: str = Depends(get_current_business))", 1)
        return sig

    content = re.sub(r"def \w+\([^)]*\)(\s*->[^:]+)?:", replacer, content)
    
    with open(file, "w") as f:
        f.write(content)

print("Routes parameter order fixed")
