#!/usr/bin/env python3
import os
import json

def get_all_files():
    files = {
        'python': [],
        'data': [],
        'config': [],
        'docs': [],
        'other': []
    }
    
    base_path = r'c:\Users\Home\OneDrive\Bureau\Nota Bot'
    
    for root, dirs, filenames in os.walk(base_path):
        # Skip cache and virtual env directories
        dirs[:] = [d for d in dirs if d not in ['.git', '.venv', '__pycache__', '.pytest_cache']]
        
        for file in filenames:
            filepath = os.path.join(root, file)
            rel_path = os.path.relpath(filepath, base_path)
            try:
                size = os.path.getsize(filepath)
                file_info = {
                    'path': rel_path,
                    'full_path': filepath,
                    'size_bytes': size,
                    'size_kb': round(size / 1024, 2)
                }
                
                if file.endswith('.py'):
                    files['python'].append(file_info)
                elif file.endswith(('.json', '.db', '.sqlite')):
                    files['data'].append(file_info)
                elif file.endswith(('.env', '.txt', '.ini', '.yaml', '.yml', '.requirements')):
                    files['config'].append(file_info)
                elif file.endswith('.md'):
                    files['docs'].append(file_info)
                else:
                    files['other'].append(file_info)
            except Exception as e:
                pass
    
    return files

if __name__ == '__main__':
    files = get_all_files()
    print(json.dumps(files, indent=2))
