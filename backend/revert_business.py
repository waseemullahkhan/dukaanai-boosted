import os
import re

routes_dir = 'app/api/routes'
for filename in os.listdir(routes_dir):
    if not filename.endswith('.py'): continue
    filepath = os.path.join(routes_dir, filename)
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Remove all instances of business_id injections
    content = re.sub(r',\s*business_id:\s*str\s*=\s*Depends\(get_current_business\)', '', content)
    content = re.sub(r'business_id:\s*str\s*=\s*Depends\(get_current_business\)\s*,?', '', content)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
print('Reverted business_id additions')
