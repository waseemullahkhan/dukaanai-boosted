import os
import re

routes_dir = 'app/api/routes'
for filename in os.listdir(routes_dir):
    if not filename.endswith('.py') or filename == '__init__.py':
        continue
    filepath = os.path.join(routes_dir, filename)
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # Find def ...(...) -> ...: or def ...(...): and add business_id
    # We will look for db: Session = Depends(get_db)
    # and replace with db: Session = Depends(get_db), business_id: str = Depends(get_current_business)
    # Be careful not to add it twice if it's already there
    
    def replacer(match):
        prefix = match.group(1)
        if 'business_id' not in prefix:
            return prefix + ', business_id: str = Depends(get_current_business)'
        return prefix

    # Regex to find db: Session = Depends(get_db) followed optionally by a comma
    new_content = re.sub(r'(db:\s*Session\s*=\s*Depends\(get_db\),?)', replacer, content)
    
    # ensure import is present
    if 'business_id: str = Depends(get_current_business)' in new_content and 'get_current_business' not in new_content:
        new_content = 'from app.core.auth import get_current_business\n' + new_content

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(new_content)

print('Routes patched successfully')
