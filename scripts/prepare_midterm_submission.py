"""Restore verified historical midterm into a new isolated directory; never overwrite."""
from pathlib import Path, PurePosixPath
import hashlib, json, shutil, zipfile

ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'submissions/midterm-20260930'
def main():
    DEST.mkdir(parents=True,exist_ok=False)
    archive=ROOT/'releases/midterm-20260918T065627428886Z.zip'
    manifest=json.loads(archive.with_suffix('.json').read_text())
    assert hashlib.sha256(archive.read_bytes()).hexdigest()==manifest['archive_sha256']
    project=DEST/'project';project.mkdir()
    with zipfile.ZipFile(archive) as z:
        assert set(z.namelist())==set(manifest['files'])
        for name,sha in manifest['files'].items():
            p=PurePosixPath(name)
            assert not p.is_absolute() and '..' not in p.parts and ':' not in name
            data=z.read(name);assert hashlib.sha256(data).hexdigest()==sha
            target=project/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
    # Separate Compose project and configurable port prevent collisions with final-term work.
    p=project/'docker-compose.yml';s=p.read_text().replace('name: game-recommender','name: playnext-midterm').replace('127.0.0.1:55432:5432','127.0.0.1:${POSTGRES_PORT:-15433}:5432');p.write_text(s)
    p=project/'.env.example';s=p.read_text().replace(':55432/',':15433/');p.write_text(s+'POSTGRES_PORT=15433\n')
    for relative in ['artifacts/m1','data/processed/m1']:
        shutil.copytree(ROOT/relative,project/relative)
    # The historical ZIP omitted CSV reports; recover only manifest-matching files.
    for m in (project/'experiments/m1').glob('*/manifest.json'):
        for name,sha in json.loads(m.read_text()).get('report_hashes',{}).items():
            target=m.parent/name
            if not target.exists():
                original=ROOT/target.relative_to(project)
                assert hashlib.sha256(original.read_bytes()).hexdigest()==sha
                shutil.copy2(original,target)
    reports=project/'output/reports'
    shutil.copytree(ROOT/'output/reports/source',reports/'source')
    shutil.copytree(ROOT/'output/reports/figures',reports/'figures')
    (reports/'qa').mkdir()
    shutil.copy2(project/'output/playwright/recommendations-desktop.png',reports/'figures/website.png')
    p=reports/'source/report_en.md';s=p.read_text(encoding='utf-8')
    s=s.replace('BPR, hybrid scoring, reranking, multi-seed analysis, and a locked final evaluation remain future work.','This submission freezes the M0-M3 baseline scope. BPR, hybrids, semantic embeddings and multi-seed extensions are reserved for the separate final-term version and are not claimed here.')
    s=s.replace('The audit was rerun successfully on 25 September 2026 without retraining or modifying the frozen quality results.','The audit is rerun for this isolated submission without retraining or modifying the frozen quality results; the accompanying submission verification records the outcome.')
    start=s.index('The latest full M2 verification on 24 September')
    end=s.index('\n\n',start)
    s=s[:start]+'The isolated submission reruns unit and database/API tests, frontend compilation and the frozen artifact audit. The dated verification file records the exact commands and outcomes, separately from the historical development evidence.'+s[end:]
    s=s.replace('The interface supports English and Vietnamese, responsive navigation, loading and error states, draft protection, and keyboard-aware dialogs. Language selection changes presentation rather than metadata, model parameters, or the research protocol.','This frozen interface uses Vietnamese labels with catalog search, preference selection and persistent account actions. Later bilingual and visual redesigns belong to the separate final-term application.')
    s=s.replace('English recommendation interface from the recorded browser verification.','Frozen midterm recommendation interface from the recorded browser verification.')
    s=s.replace('Game artwork uses current Steam image URLs with a fallback when an image is unavailable. These images are presentation assets, not model features, and may differ from historical catalog naming. ','The submission does not include the later Steam artwork or animated-background upgrade. ')
    p.write_text(s,encoding='utf-8')
    p=reports/'source/Playnext_IEEE_EN.tex';s=p.read_text(encoding='utf-8').replace('BPR, hybrid scoring, reranking, and multi-seed analysis remain unmeasured extensions.','BPR, hybrids, semantic embeddings and multi-seed extensions belong to the separate final-term version, outside this frozen M0--M3 submission.')
    s=s.replace('The latest full verification records 29 passing tests on 24 September 2026.','The isolated submission reruns unit/API tests, frontend compilation and the artifact audit; exact outcomes accompany the release.')
    p.write_text(s,encoding='utf-8')
    (DEST/'provenance.json').write_text(json.dumps({'base_archive':archive.name,'base_sha256':manifest['archive_sha256'],'scope':'M0-M3; three baselines only','changes':['isolated Compose project/port','reports aligned to frozen UI and baseline scope'],'original_files':manifest['files']},indent=2))
    print(DEST)
if __name__=='__main__':main()
