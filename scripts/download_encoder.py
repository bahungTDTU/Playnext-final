"""Download pinned public encoder files, validate hashes, never execute remote code."""
import json
import subprocess
from scripts.survey_data import ROOT,digest


def main():
    config=json.loads((ROOT/'configs/semantic.json').read_text())
    folder=ROOT/'artifacts/encoders/all-MiniLM-L6-v2';folder.mkdir(parents=True,exist_ok=True)
    for name,expected in config['files'].items():
        target=folder/name
        if target.exists():
            if digest(target)!=expected:raise ValueError(f'Existing encoder checksum mismatch: {name}')
            continue
        remote='onnx/model.onnx' if name=='model.onnx' else name
        url=f"https://huggingface.co/{config['encoder']}/resolve/{config['revision']}/{remote}"
        temp=target.with_suffix(target.suffix+'.part')
        subprocess.run(['curl.exe','-L','--fail','--retry','2',url,'-o',str(temp)],check=True)
        if digest(temp)!=expected:raise ValueError('Downloaded checksum mismatch')
        temp.rename(target)
    print('Pinned encoder checksums verified')


if __name__=='__main__':main()
