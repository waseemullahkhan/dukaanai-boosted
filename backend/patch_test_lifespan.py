import re

with open('tests/test_api.py', 'r', encoding='utf-8') as f:
    content = f.read()

# We need to mock app.main.init_db inside the client fixture
replacement = '''    import app.main
    original_init_db = app.main.init_db
    app.main.init_db = lambda *args, **kwargs: None
    
    with TestClient(app) as test_client:
        # Re-apply override in case lifespan ran against default engine
        app.dependency_overrides[get_db] = override_get_db
        app.dependency_overrides[get_current_business] = override_get_current_business
        app.dependency_overrides[get_current_user] = override_get_current_user
        yield test_client
        
    app.main.init_db = original_init_db'''

content = re.sub(
    r'    with TestClient\(app\) as test_client:\n        # Re-apply override in case lifespan ran against default engine\n        app\.dependency_overrides\[get_db\] = override_get_db\n        app\.dependency_overrides\[get_current_business\] = override_get_current_business\n        app\.dependency_overrides\[get_current_user\] = override_get_current_user\n        yield test_client',
    replacement,
    content,
    flags=re.MULTILINE
)

with open('tests/test_api.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Patched test_api.py lifespan")
