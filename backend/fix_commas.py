import os

routes_dir = 'app/api/routes'
for filename in os.listdir(routes_dir):
    if not filename.endswith('.py'): continue
    filepath = os.path.join(routes_dir, filename)
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    content = content.replace(',, business_id', ', business_id')
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
print('Fixed double commas')
