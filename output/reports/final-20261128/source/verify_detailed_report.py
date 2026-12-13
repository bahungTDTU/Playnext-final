"""Check final-report values and layout without modifying research evidence."""
import hashlib
import json
import re
from statistics import fmean
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET

import pypdfium2 as pdfium
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from docx import Document

OUT=Path(__file__).resolve().parents[1]
ROOT=OUT.parents[2]
RUN=ROOT/'output/final/f3/f3-20261023-b'
COURSE=ROOT/'experiments/course/course-20261015-b'
STEM='Playnext_Final_TDTU_FIT_EN'
QA=OUT/'qa/detailed'
QA.mkdir(exist_ok=True,parents=True)
def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))
doc=Document(OUT/(STEM+'.docx'))
def table_at(first):
    hits=[t for t in doc.tables if t.cell(0,0).text==first]
    return [[[c.text for c in row.cells] for row in t.rows] for t in hits]
methods={'Popular':'popular','Content TF-IDF':'content','ItemCF':'itemcf','BPR':'bpr','Fixed hybrid':'hybrid_fixed','Adaptive hybrid':'hybrid_adaptive','MMR hybrid':'hybrid_mmr','Semantic':'semantic','Semantic hybrid':'semantic_hybrid','Association + Popular':'association'}
raw=[r for s in (42,43,44) for r in read(RUN/f'seed{s}/evaluation/metrics.json') if r['split']=='test']
def mean(name,cohort,s,key):
    vals=[r[key] for r in raw if (r['model'],r['cohort'],r['support_size'])==(methods[name],cohort,s)]
    assert len(vals)==3
    return fmean(vals)
ranking,short,reached,buckets=table_at('Method')
for name,*out in ranking[1:]:
    assert out==[f"{mean(name,'common',s,key):.6f}" for s,key in [(1,'ndcg_at_10'),(3,'ndcg_at_10'),(5,'ndcg_at_10'),(5,'recall_at_10')]]
for name,*out in short[1:]:
    assert out==[f"{mean(name,'short_observed',s,key):.4f}" for s in (1,3) for key in ('recall_at_10','ndcg_at_10')]
for name,ndcg,coverage,ild in reached[1:]:
    assert [ndcg,coverage,ild]==[f"{mean(name,'common',5,'ndcg_at_10'):.4f}",f"{100*mean(name,'common',5,'coverage_at_10'):.2f}%",f"{mean(name,'common',5,'ild'):.4f}"]
err=read(RUN/'seed42/evaluation/errors.json')['segments']
for name,*values in buckets[1:]:
    for bucket,value in zip(('tail','middle','head'),values,strict=True):
        source=next(r for r in err if (r['cohort'],r['support'],r['model'],r['query_popularity_bucket'])==('common',5,methods[name],bucket))
        assert value==f"{source['macro_target_recall_at_10']:.4f} (n={source['users_with_targets']})"
for row,trial in zip(table_at('Number of clusters')[0][1:],read(COURSE/'seed42/clustering.json')['trials'],strict=True):
    assert row==[str(trial['k']),f"{trial['inertia']:,.2f}",f"{trial['silhouette']:.4f}"]
catalog=read(ROOT/'data/processed/final/f2/f2-l-20261021-a/contexts/seed42/catalog.json')
vectors=np.load(RUN/'seed42/train/embeddings.npy')
origin=vectors[catalog.index('440')]
for row,game_id in zip(table_at('Candidate')[0][1:],['550','620','4000','570'],strict=True):
    target=vectors[catalog.index(game_id)]
    assert abs(float(row[-1])-float(origin@target/(np.linalg.norm(origin)*np.linalg.norm(target))))<0.000001
with ZipFile(OUT/(STEM+'.docx')) as z:
    tree=ET.fromstring(z.read('word/document.xml'))
    rel=ET.fromstring(z.read('word/_rels/document.xml.rels'))
    refs=[a.get('Target') for a in rel if a.get('TargetMode')=='External']
    assert len(set(refs))==13
    ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    anchors=[p.get('{'+ns['w']+'}name','') for p in tree.findall('.//w:bookmarkStart',ns)]
    assert all('fig'+str(i) in anchors for i in range(1,10))
    assert all('tbl'+str(i) in anchors for i in range(1,27))
    logo_alt='Official logo of Ton Duc Thang University'
    logos=[s for s in doc.inline_shapes if s._inline.docPr.get('descr')==logo_alt]
    figures=len(doc.inline_shapes)-len(logos)
    assert len(logos)==2 and figures==9 and len(doc.tables)==26
    original_logo=(OUT/'source/tdtu-cover-logo.png').read_bytes()
    for s in logos:
        rid=s._inline.xpath('.//a:blip')[0].get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
        assert doc.part.related_parts[rid].blob==original_logo
pdf=pdfium.PdfDocument(OUT/(STEM+'.pdf'))
pages=[]
for idx,page in enumerate(pdf):
    tp=page.get_textpage()
    tx=tp.get_text_range().replace('\r','')
    lines=[s.strip() for s in tx.splitlines() if s.strip()]
    if idx in (0,1):
        assert all(s in tx for s in ('VIETNAM GENERAL CONFEDERATION OF LABOUR','FACULTY OF INFORMATION TECHNOLOGY','PLAYNEXT','FINAL PROJECT REPORT','NGUYỄN BÁ HÙNG','NGUYỄN BẢO LONG'))
        assert lines[-1]=='HO CHI MINH CITY, 2026'
        if idx==1:
            assert all(s in tx for s in ('523K0006','523K0014','Hoàng Anh','23K50201'))
    if idx==2:
        assert 'Abstract' in lines and 'i' in lines
    core=[s for s in lines if not s.startswith('PLAYNEXT · DATA MINING') and not re.fullmatch(r'[ivx]+|\d+',s)]
    pages.append({'page':idx+1,'lines':len(lines),'words':len(tx.split()),'first':core[:2], 'last':lines[-2:]})
    assert len(tx.strip())>15 and 'Error! Bookmark not defined' not in tx and 'Error! Reference source' not in tx
    bmp=page.render(scale=1.35)
    im=bmp.to_pil().convert('RGB')
    im.save(QA/f'page-{idx+1:02d}.jpg',quality=84)
    im.close();bmp.close();tp.close();page.close()
pdf.close()
for i in range(0,len(pages),6):
    tiles=pages[i:i+6];sheet=Image.new('RGB',(3*314,2*464),'#dfe5eb');draw=ImageDraw.Draw(sheet)
    for j,p in enumerate(tiles):
        with Image.open(QA/f"page-{p['page']:02d}.jpg") as im:
            im.thumbnail((300,422))
            x=(j%3)*314+7;y=(j//3)*464+7
            sheet.paste(im,(x,y));draw.text((x,y+425),f"PDF {p['page']:02d}",fill='#243841')
    sheet.save(QA/f'spread-{i//6+1}.jpg',quality=87)
result={'scope':'English detailed report. TDTU covers, saved F3 split scores, Course trials, Word hyperlinks and bookmarks, PDF text and page render.','pages':len(pages),'figures':figures,'cover_logos':len(logos),'tables':len(doc.tables),'external_references':len(refs),'common_score_cells':40,'short_score_cells':16,'exposure_cells':18,'bucket_cells':15,'cluster_trial_rows':3,'sha256':{ext:hashlib.sha256((OUT/(STEM+'.'+ext)).read_bytes()).hexdigest() for ext in ('docx','pdf')},'page_inventory':pages}
result['steam_mini_saved_embedding_cosines_checked']=4
(QA/'validation.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
for p in pages:
    print(f"{p['page']:2d} {p['words']:3d}w {p['lines']:2d}L "+' / '.join(p['first'])[:82])
