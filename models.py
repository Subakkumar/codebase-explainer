from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

class Explanation(db.Model):
    id           = db.Column(db.Integer, primary_key=True)
    project_name = db.Column(db.String(255), nullable=False)
    source_type  = db.Column(db.String(20))   # 'github' or 'zip'
    source       = db.Column(db.String(500))

    # Structure
    total_files     = db.Column(db.Integer, default=0)
    total_lines     = db.Column(db.Integer, default=0)
    total_functions = db.Column(db.Integer, default=0)
    total_classes   = db.Column(db.Integer, default=0)
    languages       = db.Column(db.Text)   # JSON list

    # AI-generated content
    overview        = db.Column(db.Text)   # What does this project do?
    architecture    = db.Column(db.Text)   # How is it structured?
    key_files       = db.Column(db.Text)   # JSON list of key files + descriptions
    entry_points    = db.Column(db.Text)   # JSON list
    walkthrough     = db.Column(db.Text)   # File-by-file walkthrough
    patterns        = db.Column(db.Text)   # Design patterns detected
    onboarding      = db.Column(db.Text)   # How to get started

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id':             self.id,
            'project_name':   self.project_name,
            'source_type':    self.source_type,
            'source':         self.source,
            'total_files':    self.total_files,
            'total_lines':    self.total_lines,
            'total_functions':self.total_functions,
            'total_classes':  self.total_classes,
            'languages':      json.loads(self.languages)   if self.languages   else [],
            'key_files':      json.loads(self.key_files)   if self.key_files   else [],
            'entry_points':   json.loads(self.entry_points) if self.entry_points else [],
            'overview':       self.overview,
            'architecture':   self.architecture,
            'walkthrough':    self.walkthrough,
            'patterns':       self.patterns,
            'onboarding':     self.onboarding,
            'created_at':     self.created_at.isoformat()
        }