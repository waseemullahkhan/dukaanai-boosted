import os
import re

def fix_routes():
    routes_dir = 'app/api/routes'
    
    for filename in os.listdir(routes_dir):
        if not filename.endswith('.py') or filename in ('health.py', '__init__.py'): continue
        filepath = os.path.join(routes_dir, filename)
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # Ensure import is present
        if 'get_current_business' not in content:
            content = 'from app.core.auth import get_current_business\n' + content
            
        lines = content.split('\n')
        out_lines = []
        i = 0
        while i < len(lines):
            line = lines[i]
            if line.startswith('def ') or line.startswith('async def '):
                # find the closing parenthesis of the def args
                # It could be on the same line or multiple lines.
                j = i
                def_block = []
                while j < len(lines):
                    def_block.append(lines[j])
                    if '):' in lines[j] or ') ->' in lines[j]:
                        break
                    j += 1
                
                block_str = '\n'.join(def_block)
                # Check if it needs business_id
                if ('get_db' in block_str or 'provider_dependency' in block_str) and 'business_id' not in block_str:
                    # we need to insert business_id: str = Depends(get_current_business) before the closing parenthesis
                    # replace the last ) with , business_id: str = Depends(get_current_business))
                    
                    # we will split the string at the last ) before :
                    last_paren_idx = block_str.rfind(')')
                    if last_paren_idx != -1:
                        # Check if the character before ) is (, if not, add a comma
                        char_before = block_str[last_paren_idx-1:last_paren_idx]
                        if block_str[last_paren_idx-1] == '(':
                            insertion = 'business_id: str = Depends(get_current_business)'
                        else:
                            # what if it ends with a comma already?
                            if block_str[last_paren_idx-1:last_paren_idx].strip() == ',':
                                insertion = ' business_id: str = Depends(get_current_business)'
                            else:
                                insertion = ', business_id: str = Depends(get_current_business)'
                        
                        new_block_str = block_str[:last_paren_idx] + insertion + block_str[last_paren_idx:]
                        
                        # split back into lines
                        new_lines = new_block_str.split('\n')
                        out_lines.extend(new_lines)
                        i = j
                    else:
                        out_lines.extend(def_block)
                        i = j
                else:
                    out_lines.extend(def_block)
                    i = j
            else:
                out_lines.append(line)
            i += 1
            
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write('\n'.join(out_lines))

fix_routes()
print('Patched routes via accurate matching')
