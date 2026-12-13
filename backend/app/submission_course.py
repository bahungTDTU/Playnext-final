"""Load the two public Course payloads needed by an extracted submission."""
import json

from backend.app.config import ROOT
from backend.app.course_service import CourseService
from backend.app.recommender import checked_path, sha
from ml.course_models import Association


def verified_json(folder, name, expected):
    path = checked_path(folder, name)
    if sha(path) != expected:
        raise ValueError('Course submission checksum mismatch: ' + name)
    return json.loads(path.read_text(encoding='utf8'))


class SubmissionCourseService(CourseService):
    def __init__(self, pointer, base):
        self.run_id = pointer['run_id']
        if pointer['seed'] != 42 or self.run_id != 'course-20261015-b':
            raise ValueError('Unsupported Course submission')
        self.folder = checked_path(ROOT/'experiments/course', self.run_id)
        manifest = verified_json(self.folder, 'manifest.json', pointer['manifest_sha256'])
        audit = verified_json(self.folder, 'verification.json', pointer['verification_sha256'])
        if audit['status'] != 'passed' or audit['manifest_sha256'] != pointer['manifest_sha256']:
            raise ValueError('Course acceptance mismatch')
        if sha(ROOT/'ml/course_models.py') != manifest['code_hashes']['ml/course_models.py']:
            raise ValueError('Course model implementation changed')
        parent = next(p for p in manifest['parents'] if p['m4'].endswith('seed42'))
        m4 = verified_json(checked_path(ROOT/'experiments/m4', parent['m4']), 'manifest.json', parent['m4_manifest_sha256'])
        model_path = 'model/base/model.json'
        hashes = {k.replace('\\','/'):v for k,v in m4['artifact_hashes'].items()}
        model = verified_json(checked_path(ROOT, m4['artifact_path']), model_path, hashes[model_path])
        if base.catalog != model['catalog']:
            raise ValueError('Course and serving catalog differ')
        rules_name = 'seed42/rules.json'
        rules = verified_json(checked_path(ROOT, manifest['artifact_path']), rules_name, manifest['artifact_hashes'][rules_name])
        self.model = Association(base, rules)
        self.summary = verified_json(self.folder, 'summary.json', manifest['report_hashes']['summary.json'])
