import os
import ast
import json
from pathlib import Path
from typing import Dict, List

SKIP_DIRS = {
    'venv', 'env', '.git', '__pycache__', 'node_modules',
    '.pytest_cache', 'dist', 'build', '.eggs', 'coverage',
    '.idea', '.vscode', 'migrations'
}

LANG_MAP = {
    '.py':   'Python',
    '.js':   'JavaScript',
    '.ts':   'TypeScript',
    '.html': 'HTML',
    '.css':  'CSS',
    '.sql':  'SQL',
    '.md':   'Markdown',
    '.json': 'JSON',
    '.yaml': 'YAML',
    '.yml':  'YAML',
    '.sh':   'Shell',
    '.txt':  'Text',
}

IMPORTANT_FILES = {
    'app.py', 'main.py', 'index.py', 'server.py', 'run.py',
    'manage.py', 'wsgi.py', 'asgi.py',
    'models.py', 'routes.py', 'views.py', 'controllers.py',
    'config.py', 'settings.py', 'constants.py',
    'utils.py', 'helpers.py', 'middleware.py',
    'requirements.txt', 'package.json', 'setup.py', 'pyproject.toml',
    'readme.md', 'readme.rst', 'dockerfile', 'docker-compose.yml',
    '.env.example',
}


def parse_codebase(root_path: str) -> Dict:
    """
    Walk the entire codebase and extract structured information.
    Returns a rich dict ready for AI analysis.
    """
    result = {
        'total_files':      0,
        'total_lines':      0,
        'total_functions':  0,
        'total_classes':    0,
        'languages':        {},
        'files':            [],       # All files with metadata
        'key_files':        [],       # Important files with content snippets
        'entry_points':     [],
        'dependencies':     [],
        'structure_tree':   ''
    }

    # ── Walk all files ─────────────────────────────────
    for dirpath, dirs, files in os.walk(root_path):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]

        rel_dir = os.path.relpath(dirpath, root_path)
        for filename in sorted(files):
            filepath = os.path.join(dirpath, filename)
            ext      = Path(filename).suffix.lower()
            lang     = LANG_MAP.get(ext, 'Other')

            try:
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
            except Exception:
                continue

            lines = content.splitlines()
            result['total_files'] += 1
            result['total_lines'] += len(lines)
            result['languages'][lang] = result['languages'].get(lang, 0) + 1

            file_info = {
                'name':     filename,
                'rel_path': os.path.join(rel_dir, filename).replace('\\', '/').lstrip('./'),
                'ext':      ext,
                'lang':     lang,
                'lines':    len(lines),
                'snippet':  '\n'.join(lines[:30]) if lines else ''
            }

            # ── Python-specific analysis ───────────────
            if ext == '.py':
                py_info = _analyze_python(content, filepath)
                result['total_functions'] += py_info['functions']
                result['total_classes']   += py_info['classes']
                file_info.update(py_info)

            # ── Detect entry points ────────────────────
            if filename.lower() in {'app.py', 'main.py', 'run.py',
                                    'server.py', 'manage.py', 'index.py'}:
                result['entry_points'].append(file_info['rel_path'])

            # ── Collect dependencies ───────────────────
            if filename == 'requirements.txt':
                result['dependencies'] = [
                    l.strip() for l in lines
                    if l.strip() and not l.startswith('#')
                ]

            result['files'].append(file_info)

            # ── Key files (curated) ────────────────────
            if filename.lower() in IMPORTANT_FILES and len(content) < 8000:
                result['key_files'].append({
                    'name':    filename,
                    'path':    file_info['rel_path'],
                    'lang':    lang,
                    'lines':   len(lines),
                    'content': content[:3000]   # First 3K chars
                })

    # ── Build directory tree ───────────────────────────
    result['structure_tree'] = _build_tree(root_path)

    # Sort languages by count
    result['languages'] = dict(
        sorted(result['languages'].items(), key=lambda x: x[1], reverse=True)
    )

    return result


def _analyze_python(content: str, filepath: str) -> Dict:
    info = {
        'functions': 0, 'classes': 0,
        'imports': [], 'func_names': [], 'class_names': []
    }
    try:
        tree = ast.parse(content)
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                info['functions']  += 1
                info['func_names'].append(node.name)
            elif isinstance(node, ast.ClassDef):
                info['classes']    += 1
                info['class_names'].append(node.name)
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    info['imports'].append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    info['imports'].append(node.module)
    except SyntaxError:
        pass
    return info


def _build_tree(root_path: str, max_depth: int = 3) -> str:
    lines = []
    root_name = os.path.basename(root_path)
    lines.append(f'{root_name}/')

    def walk(path: str, prefix: str, depth: int):
        if depth > max_depth:
            return
        try:
            entries = sorted(os.scandir(path), key=lambda e: (e.is_file(), e.name))
        except PermissionError:
            return

        entries = [e for e in entries if e.name not in SKIP_DIRS]
        for i, entry in enumerate(entries):
            is_last    = i == len(entries) - 1
            connector  = '└── ' if is_last else '├── '
            new_prefix = prefix + ('    ' if is_last else '│   ')
            lines.append(f'{prefix}{connector}{entry.name}{"/" if entry.is_dir() else ""}')
            if entry.is_dir():
                walk(entry.path, new_prefix, depth + 1)

    walk(root_path, '', 1)
    return '\n'.join(lines)


def build_ai_context(parsed: Dict, max_chars: int = 6000) -> str:
    """Build a concise context string for the AI prompt."""
    parts = []

    # Overview stats
    langs = ', '.join(f'{k}({v})' for k, v in list(parsed['languages'].items())[:5])
    parts.append(f"""=== CODEBASE STATS ===
Files: {parsed['total_files']} | Lines: {parsed['total_lines']:,} | Functions: {parsed['total_functions']} | Classes: {parsed['total_classes']}
Languages: {langs}
Entry points: {', '.join(parsed['entry_points']) or 'None detected'}
Dependencies: {', '.join(parsed['dependencies'][:15]) or 'None'}""")

    # Directory tree
    parts.append(f"\n=== DIRECTORY STRUCTURE ===\n{parsed['structure_tree']}")

    # Key files content
    used = sum(len(p) for p in parts)
    for kf in parsed['key_files']:
        chunk = f"\n=== {kf['path']} ({kf['lines']} lines) ===\n{kf['content']}\n"
        if used + len(chunk) > max_chars:
            break
        parts.append(chunk)
        used += len(chunk)

    return '\n'.join(parts)