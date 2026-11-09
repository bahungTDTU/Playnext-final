"""Enable a fully audited, catalog-compatible course demo; no model fit or DB write."""
import argparse
import re
from backend.app.config import ROOT
from backend.app.course_service import CourseService
from backend.app.recommender import RecommendationService, sha
from ml.run_course import read
from scripts.survey_data import write_json


def enable(run_id):
    if not re.fullmatch(r'[A-Za-z0-9_-]+',run_id):raise ValueError('Invalid run ID')
    folder=ROOT/'experiments/course'/run_id
    audit=read(folder/'verification.json')
    if audit['status']!='passed' or audit['manifest_sha256']!=sha(folder/'manifest.json'):
        raise ValueError('Study needs independent audit')
    pointer={'run_id':run_id,'seed':42,'manifest_sha256':sha(folder/'manifest.json'),
             'verification_sha256':sha(folder/'verification.json')}
    CourseService(pointer,RecommendationService().model)
    write_json(ROOT/'configs/course-serving.json',pointer)
    print('Enabled audited course demo. Restart the API; the default recommendation method is unchanged.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--run-id',required=True)
    enable(parser.parse_args().run_id)
