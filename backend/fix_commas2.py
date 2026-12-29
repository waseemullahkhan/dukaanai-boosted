import os
import re

routes_dir = 'app/api/routes'
for filename in os.listdir(routes_dir):
    if not filename.endswith('.py'): continue
    filepath = os.path.join(routes_dir, filename)
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # ensure comma after get_db if next line doesn't start with )
    content = re.sub(r'(db:\s*Session\s*=\s*Depends\(get_db\))\s+business_id:\s*str', r'\1,\n    business_id: str', content)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
print('Fixed missing commas')
