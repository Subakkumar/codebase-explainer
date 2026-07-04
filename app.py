import os
import json
import zipfile
import shutil
import tempfile
from flask import Flask, render_template, request, jsonify
from models import db, Explanation
from parser import parse_codebase, build_ai_context
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI']        = 'sqlite:///codebase_explainer.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY']                     = 'codebaseexplainersecret'
app.config['MAX_CONTENT_LENGTH']             = 52428800

db.init_app(app)
client = Groq(api_key=os.getenv('GROQ_API_KEY'))

with app.app_context():
    db.create_all()

# ── Groq helper ────────────────────────────────────────
def ask_groq(prompt: str, max_tokens: int = 1024) -> str:
    response = client.chat.completions.create(
        model='llama-3.3-70b-versatile',
        messages=[{'role': 'user', 'content': prompt}],
        max_tokens=max_tokens,
        temperature=0.3
    )
    return response.choices[0].message.content

# ── AI Analysis ─────────────────────────────────────────
def generate_explanation(project_name: str, parsed: dict) -> dict:
    context = build_ai_context(parsed)

    # 1 — Overview
    overview = ask_groq(f"""You are a senior developer onboarding a new team member.

Project: {project_name}
{context}

Write a clear 3-4 sentence overview:
- What does this project do?
- Who is it for?
- What problem does it solve?

Be specific. No fluff.""", 400)

    # 2 — Architecture
    architecture = ask_groq(f"""You are a senior developer explaining code architecture.

Project: {project_name}
{context}

Describe the architecture in 4-6 sentences:
- How is the code organized?
- What are the main components/layers?
- How do they interact?
- What architectural patterns are used (MVC, microservices, etc.)?""", 500)

    # 3 — Key files
    key_files_raw = ask_groq(f"""You are onboarding a new developer.

Project: {project_name}
{context}

List the 5 most important files a new developer should read first.
For each file respond in this exact format (one per line):
FILENAME | ROLE | ONE_SENTENCE_DESCRIPTION

Example:
app.py | Entry Point | Main Flask application that wires all routes and middleware together""", 400)

    key_files = []
    for line in key_files_raw.strip().split('\n'):
        if '|' in line:
            parts = [p.strip() for p in line.split('|')]
            if len(parts) >= 3:
                key_files.append({
                    'file': parts[0],
                    'role': parts[1],
                    'desc': parts[2]
                })

    # 4 — Walkthrough
    walkthrough = ask_groq(f"""You are writing technical documentation for a new developer.

Project: {project_name}
{context}

Write a file-by-file walkthrough of the most important files.
For each file explain:
- What it does
- Key functions/classes inside it
- How it connects to other files

Keep each file explanation to 2-3 sentences. Cover 4-6 files.""", 700)

    # 5 — Patterns
    patterns = ask_groq(f"""You are a software architect reviewing a codebase.

Project: {project_name}
{context}

In 3-5 sentences identify:
1. Design patterns used (MVC, Repository, Factory, etc.)
2. Code organization style
3. Any notable technical decisions
4. One thing done particularly well""", 350)

    # 6 — Onboarding
    onboarding = ask_groq(f"""You are writing a quick-start guide for a new developer joining this project.

Project: {project_name}
{context}

Write step-by-step onboarding instructions:
1. How to set up the project locally
2. What to read first
3. Where the main logic lives
4. How to run tests (if any)
5. One tip for understanding the codebase faster

Be practical and specific.""", 500)

    return {
        'overview':     overview,
        'architecture': architecture,
        'key_files':    key_files,
        'walkthrough':  walkthrough,
        'patterns':     patterns,
        'onboarding':   onboarding
    }

# ── Core processing ────────────────────────────────────
def process_codebase(code_path: str, project_name: str,
                     source_type: str, source: str) -> dict:
    parsed     = parse_codebase(code_path)
    explained  = generate_explanation(project_name, parsed)

    langs = list(parsed['languages'].keys())

    record = Explanation(
        project_name    = project_name,
        source_type     = source_type,
        source          = source,
        total_files     = parsed['total_files'],
        total_lines     = parsed['total_lines'],
        total_functions = parsed['total_functions'],
        total_classes   = parsed['total_classes'],
        languages       = json.dumps(langs),
        key_files       = json.dumps(explained['key_files']),
        entry_points    = json.dumps(parsed['entry_points']),
        overview        = explained['overview'],
        architecture    = explained['architecture'],
        walkthrough     = explained['walkthrough'],
        patterns        = explained['patterns'],
        onboarding      = explained['onboarding']
    )
    db.session.add(record)
    db.session.commit()

    result = record.to_dict()
    result['structure_tree'] = parsed['structure_tree']
    result['dependencies']   = parsed['dependencies']
    return result

# ── Routes ─────────────────────────────────────────────
@app.route('/')
def index():
    explanations = Explanation.query.order_by(
        Explanation.created_at.desc()).limit(10).all()
    return render_template('index.html', explanations=explanations)

@app.route('/explanation/<int:exp_id>')
def view_explanation(exp_id):
    exp = Explanation.query.get_or_404(exp_id)
    return render_template('explanation.html', exp=exp)

@app.route('/api/upload', methods=['POST'])
def upload():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400

    file = request.files['file']
    if not file.filename or not file.filename.endswith('.zip'):
        return jsonify({'error': 'Please upload a .zip file'}), 400

    temp_dir = None
    try:
        temp_dir    = tempfile.mkdtemp()
        zip_path    = os.path.join(temp_dir, file.filename)
        extract_dir = os.path.join(temp_dir, 'extracted')
        os.makedirs(extract_dir)

        file.save(zip_path)
        with zipfile.ZipFile(zip_path, 'r') as z:
            z.extractall(extract_dir)

        project_name = os.path.splitext(file.filename)[0]
        result       = process_codebase(
            extract_dir, project_name, 'zip', file.filename)

        return jsonify({'success': True, **result})

    except zipfile.BadZipFile:
        return jsonify({'error': 'Invalid zip file'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 400
    finally:
        if temp_dir and os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, ignore_errors=True)

@app.route('/api/github', methods=['POST'])
def analyze_github():
    data     = request.get_json() or {}
    repo_url = data.get('repo_url', '').strip()

    if not repo_url or 'github.com' not in repo_url:
        return jsonify({'error': 'Please enter a valid GitHub URL'}), 400

    temp_dir = None
    try:
        from git import Repo
        temp_dir = tempfile.mkdtemp()
        repo_dir = os.path.join(temp_dir, 'repo')

        Repo.clone_from(repo_url, repo_dir, depth=1)

        project_name = repo_url.rstrip('/').split('/')[-1].replace('.git', '')
        result       = process_codebase(
            repo_dir, project_name, 'github', repo_url)

        return jsonify({'success': True, **result})

    except Exception as e:
        return jsonify({'error': str(e)}), 400
    finally:
        if temp_dir and os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, ignore_errors=True)

@app.route('/api/explanation/<int:exp_id>')
def get_explanation(exp_id):
    exp = Explanation.query.get(exp_id)
    if not exp:
        return jsonify({'error': 'Not found'}), 404
    return jsonify(exp.to_dict())

@app.route('/api/explanations')
def list_explanations():
    exps = Explanation.query.order_by(
        Explanation.created_at.desc()).limit(20).all()
    return jsonify([e.to_dict() for e in exps])

if __name__ == '__main__':
    app.run(debug=True, port=5010)