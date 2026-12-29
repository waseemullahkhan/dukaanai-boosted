import os
routes_dir = 'app/api/routes'
for filename in os.listdir(routes_dir):
    if not filename.endswith('.py'): continue
    filepath = os.path.join(routes_dir, filename)
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # We want to replace:
    #     db: Session = Depends(get_db), business_id: str = Depends(get_current_business)
    #     business_id: str = Depends(get_current_business)
    # with just:
    #     db: Session = Depends(get_db), business_id: str = Depends(get_current_business)
    
    import re
    content = re.sub(r'(db:\s*Session\s*=\s*Depends\(get_db\)[,]*\s*business_id:\s*str\s*=\s*Depends\(get_current_business\)[,]*)\s*business_id:\s*str\s*=\s*Depends\(get_current_business\)[,]*', r'\1', content)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
print('Fixed duplicate business_id')
