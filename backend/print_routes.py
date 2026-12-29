from app.main import create_app
from fastapi.routing import APIRoute
app = create_app()

print('| Endpoint | Method | Auth Dependency | Business Scoping | Required Role |')
print('|----------|--------|-----------------|------------------|---------------|')

for route in app.routes:
    if isinstance(route, APIRoute):
        deps = [d.dependency.__name__ for d in route.dependencies if hasattr(d, 'dependency') and hasattr(d.dependency, '__name__')]
        
        # also check route.endpoint parameters
        import inspect
        sig = inspect.signature(route.endpoint)
        for param in sig.parameters.values():
            if hasattr(param.default, 'dependency') and hasattr(param.default.dependency, '__name__'):
                if param.default.dependency.__name__ not in deps:
                    deps.append(param.default.dependency.__name__)

        auth_dep = 'None (Unprotected)'
        if 'get_current_business' in deps:
            auth_dep = 'get_current_business'
        elif 'get_current_user' in deps:
            auth_dep = 'get_current_user'
        elif 'get_current_membership' in deps:
            auth_dep = 'get_current_membership'
            
        role = 'Any'
        for d in deps:
            if 'require_business_role' in d: # this is a bit trickier, but let's just see
                pass
        # manual check for role_checker
        for param in sig.parameters.values():
            if hasattr(param.default, 'dependency') and param.default.dependency.__name__ == 'role_checker':
                role = 'Admin/Owner (role_checker)'

        scoping = 'Yes (business_id)' if 'get_current_business' in deps else 'No'
        if route.path == '/health' or route.path == '/api/health': scoping = 'N/A'

        methods = ', '.join(route.methods - {'HEAD', 'OPTIONS'})
        
        print(f"| {route.path} | {methods} | {auth_dep} | {scoping} | {role} |")
