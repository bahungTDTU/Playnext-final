"""Build Group 6's full academic report from the editorial text and accepted evidence."""
from pathlib import Path
import json
import re
from PIL import Image
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.enum.section import WD_SECTION_START
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.shared import Cm, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from detailed_figures import make

HERE = Path(__file__).resolve().parent
OUT = HERE.parent
ROOT = OUT.parents[2]
F3 = ROOT / 'output/final/f3/f3-20261023-b'
COURSE = ROOT / 'experiments/course/course-20261015-b'
FIGS = OUT / 'figures/detailed'
DOC = OUT / 'Playnext_Final_TDTU_FIT_EN.docx'
def read_json(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))
def node(tag, **attrs):
    el=OxmlElement('w:'+tag)
    for k,v in attrs.items():
        el.set(qn('w:'+k),str(v))
    return el
def fld(p, instruction, placeholder='1'):
    p.add_run()._r.append(node('fldChar',fldCharType='begin'))
    it = node('instrText')
    it.set(qn('xml:space'),'preserve')
    it.text = ' '+instruction+' '
    p.add_run()._r.append(it)
    p.add_run()._r.append(node('fldChar',fldCharType='separate'))
    p.add_run(placeholder)
    p.add_run()._r.append(node('fldChar',fldCharType='end'))
def style(p, size=None, bold=False, italic=False):
    for r in p.runs:
        if size: r.font.size=Pt(size)
        if bold: r.bold=True
        if italic: r.italic=True
def color(hexvalue):
    return RGBColor.from_string(hexvalue)
def linked(p,label,url):
    rel_id=p.part.relate_to(url,RT.HYPERLINK,is_external=True)
    a=node('hyperlink')
    a.set(qn('r:id'), rel_id)
    r=node('r');pr=node('rPr')
    pr.append(node('color',val='245375'));pr.append(node('u',val='single'))
    r.append(pr);t=node('t');t.text=label;r.append(t);a.append(r);p._p.append(a)

NAMES={'popular':'Popular','content':'Content TF-IDF','itemcf':'ItemCF','bpr':'BPR','hybrid_fixed':'Fixed hybrid','hybrid_adaptive':'Adaptive hybrid','hybrid_mmr':'MMR hybrid','semantic':'Semantic','semantic_hybrid':'Semantic hybrid','association':'Association + Popular'}
metrics={(r['model'],r['cohort'],r['support']):r for r in read_json(F3/'report/summary.json')['rows']}
def score(m,c,s,metric):
    return metrics[m,c,s][metric]['mean']
def data_table(key):
    if key=='ranking':
        title='Ranking on common development-test users, mean across seeds [P3]'
        head=['Method','NDCG@10 · 1 known','NDCG@10 · 3 known','NDCG@10 · 5 known','Recall@10 · 5 known']
        rows=[[label]+[f"{score(m,'common',s,'ndcg_at_10'):.6f}" for s in (1,3,5)]+[f"{score(m,'common',5,'recall_at_10'):.6f}"] for m,label in NAMES.items()]
    if key=='short':
        title='Short-observed cohort, macro averages across seeds [P3]'
        head=['Method','Recall@10 · 1 known','NDCG@10 · 1 known','Recall@10 · 3 known','NDCG@10 · 3 known']
        rows=[[NAMES[m]]+[f"{score(m,'short_observed',s,k):.4f}" for s in (1,3) for k in ('recall_at_10','ndcg_at_10')] for m in ('popular','association','bpr','itemcf')]
    if key=='exposure':
        title='Accuracy, exposure and diversity at five known games, common cohort [P3]'
        head=['Method','NDCG@10','Coverage','ILD']
        rows=[[NAMES[m],f"{score(m,'common',5,'ndcg_at_10'):.4f}",f"{100*score(m,'common',5,'coverage_at_10'):.2f}%",f"{score(m,'common',5,'ild'):.4f}"] for m in ('popular','itemcf','association','hybrid_fixed','hybrid_adaptive','hybrid_mmr')]
    if key=='cluster':
        title='K-means trials on the Course catalog, seed 42 [P4]'
        head=['Number of clusters','Within-cluster SSE','Mean silhouette (1,000 items)']
        rows=[[r['k'],f"{r['inertia']:,.2f}",f"{r['silhouette']:.4f}"] for r in read_json(COURSE/'seed42/clustering.json')['trials']]
    if key=='errors':
        title='Target recall by train popularity, seed 42, common cohort, five known [P3]'
        head=['Method','Tail recall','Middle recall','Head recall']
        errors=read_json(F3/'seed42/evaluation/errors.json')['segments']
        def val(m,b):
            result=next(r for r in errors if (r['model'],r['cohort'],r['support'],r['query_popularity_bucket'])==(m,'common',5,b))
            return f"{result['macro_target_recall_at_10']:.4f} (n={result['users_with_targets']})"
        rows=[[NAMES[m]]+[val(m,b) for b in ('tail','middle','head')] for m in ('popular','itemcf','bpr','association','content')]
    if key=='configs':
        title='Validation-selected settings for the full V1 rankers [P3]'
        head=['Setting','Seed 42','Seed 43','Seed 44']
        selected=[read_json(F3/f'seed{s}/train/selection.json') for s in (42,43,44)]
        rows=[]
        for name,fn in [('ItemCF neighbors',lambda x:x['neighbors']),('BPR dimensions / regularization / epochs',lambda x:' / '.join(str(x['bpr'][k]) for k in ('dimension','regularization','epochs'))),('Fixed TF-IDF weight α',lambda x:x['alpha']),('Adaptive parameter a',lambda x:x['a']),('MMR base and λ',lambda x:x['mmr_base'].replace('hybrid_','')+' / '+str(x['mmr_lambda'])),('Semantic fusion weight α',lambda x:x['semantic_alpha']),('Apriori count / confidence',lambda x:str(x['association']['min_count'])+' / '+str(x['association']['min_confidence']))]:
            rows.append([name]+[fn(x) for x in selected])
    return title,[head]+rows

REFS=[
('UC San Diego, McAuley Lab. Steam video game and bundle data. Recommender Systems Datasets, Version 1 reviews and Version 2 item metadata.','Dataset and source links','https://cseweb.ucsd.edu/~jmcauley/datasets.html#steam_data'),
('W.-C. Kang and J. McAuley. Self-Attentive Sequential Recommendation. IEEE International Conference on Data Mining, 2018.','Author manuscript','https://arxiv.org/abs/1808.09781'),
('M. Wan and J. McAuley. Item Recommendation on Monotonic Behavior Chains. ACM Conference on Recommender Systems, 2018.','Author manuscript','https://cseweb.ucsd.edu/~jmcauley/pdfs/recsys18b.pdf'),
('A. Pathak, K. Gupta and J. McAuley. Generating and Personalizing Bundle Recommendations on Steam. ACM SIGIR, 2017, pp. 1073–1076.','Publisher record','https://doi.org/10.1145/3077136.3080724'),
('B. Sarwar, G. Karypis, J. Konstan and J. Riedl. Item-Based Collaborative Filtering Recommendation Algorithms. WWW, 2001, pp. 285–295.','Publisher record','https://doi.org/10.1145/371920.372071'),
('S. Rendle, C. Freudenthaler, Z. Gantner and L. Schmidt-Thieme. BPR: Bayesian Personalized Ranking from Implicit Feedback. UAI, 2009, pp. 452–461.','Author manuscript','https://arxiv.org/abs/1205.2618'),
('Sentence Transformers. all-MiniLM-L6-v2. Model card describing training, pooling and dimensionality.','Model card','https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2'),
('R. Agrawal and R. Srikant. Fast Algorithms for Mining Association Rules. VLDB, 1994, pp. 487–499.','Conference paper','https://www.vldb.org/conf/1994/P487.PDF'),
('J. Carbonell and J. Goldstein. The Use of MMR, Diversity-Based Reranking for Reordering Documents and Producing Summaries. ACM SIGIR, 1998, pp. 335–336.','Publisher record','https://doi.org/10.1145/290941.291025'),
('scikit-learn developers. KMeans, scikit-learn 1.6 documentation. Algorithm, initialization and inertia.','API documentation','https://scikit-learn.org/1.6/modules/generated/sklearn.cluster.KMeans.html'),
('K. Järvelin and J. Kekäläinen. Cumulated Gain-Based Evaluation of IR Techniques. ACM Transactions on Information Systems, 20(4), 2002, pp. 422–446.','Publisher record','https://doi.org/10.1145/582415.582418'),
('scikit-learn developers. TfidfVectorizer, scikit-learn 1.6 documentation. Smoothed IDF and normalization.','API documentation','https://scikit-learn.org/1.6/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html'),
('P. J. Rousseeuw. Silhouettes: A Graphical Aid to the Interpretation and Validation of Cluster Analysis. Journal of Computational and Applied Mathematics, 20, 1987, pp. 53–65.','Publisher record','https://doi.org/10.1016/0377-0427(87)90125-7')]
def source_lines():
    return [line.strip() for f in ('detailed_report.md','detailed_methods.md','detailed_results.md','detailed_appendices.md') for line in (HERE/f).read_text(encoding='utf-8').splitlines() if line.strip()]
def setup(d):
    sec=d.sections[0]
    sec.page_width=Cm(21);sec.page_height=Cm(29.7)
    sec.left_margin=Cm(3);sec.right_margin=Cm(2);sec.top_margin=sec.bottom_margin=Cm(2.5)
    sec.header_distance=sec.footer_distance=Cm(1.2)
    for name,size in [('Normal',12),('Title',23),('Heading 1',18),('Heading 2',14),('Heading 3',12),('Caption',10)]:
        st=d.styles[name];st.font.name='Times New Roman';st.font.size=Pt(size);st.font.color.rgb=color('141F2B')
        rfonts=st.element.get_or_add_rPr().get_or_add_rFonts()
        for attr in list(rfonts.attrib): del rfonts.attrib[attr]
        for k in ('ascii','hAnsi','eastAsia','cs'):rfonts.set(qn('w:'+k),'Times New Roman')
        for b in st.element.xpath('.//w:pBdr'): b.getparent().remove(b)
    normal=d.styles['Normal']
    normal.paragraph_format.line_spacing=1.18
    normal.paragraph_format.space_after=Pt(7)
    normal.paragraph_format.widow_control=True
    normal.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
    for name in ('Heading 1','Heading 2','Heading 3'):
        st=d.styles[name];st.font.bold=True;st.paragraph_format.keep_with_next=True
        st.paragraph_format.space_before=Pt(7);st.paragraph_format.space_after=Pt(6)
        st.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.LEFT
    for level in (1,2):
        name='TOC '+str(level)
        st=d.styles[name] if name in d.styles else d.styles.add_style(name,WD_STYLE_TYPE.PARAGRAPH)
        st.font.name='Times New Roman';st.font.size=Pt(11);st.font.bold=(level==1)
        st.paragraph_format.space_after=Pt(3);st.paragraph_format.line_spacing=1.07
        st.paragraph_format.left_indent=Cm(0.55 if level==2 else 0)
        st.paragraph_format.keep_with_next=(level==1)
    d.core_properties.title='Playnext — Personalized Game Recommendation for Users with Sparse Interaction Histories'
    d.core_properties.author='Nguyễn Bá Hùng and Nguyễn Bảo Long'
    d.core_properties.subject='Data Mining and Knowledge Discovery · Group 6 · Final project'
def centered(d,s,size,bold=False,before=0,after=6):
    p=d.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before=Pt(before);p.paragraph_format.space_after=Pt(after)
    r=p.add_run(s);r.bold=bold;r.font.size=Pt(size);return p
def section(d, roman):
    sec=d.add_section(WD_SECTION_START.NEW_PAGE)
    sec.header.is_linked_to_previous=False;sec.footer.is_linked_to_previous=False
    sec.different_first_page_header_footer=False
    for old in sec._sectPr.findall(qn('w:pgNumType')):sec._sectPr.remove(old)
    sec._sectPr.append(node('pgNumType',fmt='lowerRoman' if roman else 'decimal',start=1))
    p=sec.header.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.RIGHT
    r=p.add_run('PLAYNEXT   ·   DATA MINING AND KNOWLEDGE DISCOVERY');r.font.size=Pt(8);r.font.color.rgb=color('466079')
    p=sec.footer.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.CENTER;fld(p,'PAGE')
def bookmark(p,name,num):
    p._p.insert(1 if p._p.pPr is not None else 0,node('bookmarkStart',id=num,name=name))
    p._p.append(node('bookmarkEnd',id=num))
def heading(d,s,level,new=False):
    p=d.add_heading(s,level);p.paragraph_format.page_break_before=new
    return p
def cap(d,title,key,num,top):
    p=d.add_paragraph()
    p.alignment=WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.keep_with_next=top;p.paragraph_format.space_after=Pt(5)
    p.paragraph_format.space_before=Pt(5);p.paragraph_format.line_spacing=1.07
    r=p.add_run(title);r.font.size=Pt(10);r.italic=True;r.font.color.rgb=color('25475C')
    bookmark(p,key,num)
def widths(rows):
    n=len(rows[0]);title=rows[0][0]
    if title=='ID':return [1.4,14.6]
    if n==2:return [4.8,11.2]
    if n==3:
        if title in ('Stage','File and unit','Layer','Research question'):return [3.2,5.0,7.8]
        if title=='Presenter':return [4.6,3.4,8]
        return [4.2,5.8,6]
    if n==4:return [5.2,3.6,3.6,3.6]
    if n==5:return [4.3,2.925,2.925,2.925,2.925]
    return [3.65]+[12.35/(n-1)]*(n-1)
def grid(d, rows):
    n=len(rows[0]);t=d.add_table(rows=0,cols=n);t.autofit=False;t.alignment=WD_TABLE_ALIGNMENT.CENTER
    for col,w in zip(t.columns,widths(rows),strict=True):col.width=Cm(w)
    for i,items in enumerate(rows):
        assert len(items)==n,items
        row=t.add_row();pr=row._tr.get_or_add_trPr();pr.append(node('cantSplit'))
        if i==0: pr.append(node('tblHeader'))
        for cell,txt,w in zip(row.cells,items,widths(rows),strict=True):
            cell.width=Cm(w);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            cp=cell._tc.get_or_add_tcPr()
            cp.append(node('shd',fill='DCE7ED' if i==0 else ('F1F5F7' if i%2 else 'FFFFFF')))
            p=cell.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.LEFT;p.paragraph_format.line_spacing=1.04
            p.paragraph_format.space_before=p.paragraph_format.space_after=Pt(3);r=p.add_run(str(txt));r.bold=(i==0);r.font.size=Pt(10.2)
def indexline(d,label,target,num):
    p=d.add_paragraph();f=p.paragraph_format;f.space_after=Pt(3);f.line_spacing=1.04
    p.alignment=WD_ALIGN_PARAGRAPH.LEFT;f.tab_stops.add_tab_stop(Cm(15.8),WD_TAB_ALIGNMENT.RIGHT,WD_TAB_LEADER.DOTS)
    p.add_run(label+'\t');fld(p,'PAGEREF '+target+' '+chr(92)+'h',str(num));style(p,10.5)
def report_cover(d, inner=False):
    # TDTU English forms 1E and 2E adapted to a course project.
    first=centered(d,'VIETNAM GENERAL CONFEDERATION OF LABOUR',14,after=1)
    first.paragraph_format.page_break_before=inner
    centered(d,'TON DUC THANG UNIVERSITY',14,True,after=1)
    centered(d,'FACULTY OF INFORMATION TECHNOLOGY',14,True,after=9)
    p=d.add_paragraph()
    p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after=Pt(33 if inner else 49)
    logo=p.add_run().add_picture(str(HERE/'tdtu-cover-logo.png'),width=Cm(4.2))
    logo._inline.docPr.set('descr','Official logo of Ton Duc Thang University')
    names=('NGUYỄN BÁ HÙNG','NGUYỄN BẢO LONG')
    if inner:
        names=('NGUYỄN BÁ HÙNG  –  523K0006','NGUYỄN BẢO LONG  –  523K0014')
    centered(d,'\n'.join(names),14,True,after=2)
    if inner:
        centered(d,'Group 6  ·  Class 23K50201',13,after=0)
    centered(d,'PLAYNEXT\nPersonalized Game Recommendation\nfor Users with Sparse Interaction Histories',
             22 if inner else 24,True,24 if inner else 36,0)
    centered(d,'FINAL PROJECT REPORT',20 if inner else 22,True,24 if inner else 35,1)
    centered(d,'Data Mining and Knowledge Discovery',20 if inner else 22,True,after=0)
    if inner:
        centered(d,'Advised by',14,before=24,after=0)
        centered(d,'Hoàng Anh',14,True,after=0)
    centered(d,'HO CHI MINH CITY, 2026',14,True,46 if inner else 88,0)

def main():
    make(FIGS);d=Document();setup(d)
    report_cover(d)
    report_cover(d,inner=True)
    section(d,True)
    heading(d,'Abstract',0)
    for s in [
        'Steam reviews offer sparse evidence about game preferences. This study asks how well ten ranking methods recover held-out positive reviews when only one, three or five games are supplied for a user. From 59,305 review observations, Group 6 extracted 47,492 unique positive user–game pairs joined to metadata. The full inventory contains 25,485 users, 13,104 of whom have exactly one retained positive. This distribution makes the choice of evaluation cohort central to the research question.',
        'We fitted popularity, content, collaborative, latent-factor, semantic, hybrid and association-based models using train-only catalogs in three user-disjoint splits. Validation selected the configurations before development-test evaluation. Popular had the highest mean NDCG@10 at one and three supplied games. At five, association rules with popularity backfill reached 0.185439 against 0.177560 for Popular. All three conditional paired intervals for their difference included zero. ItemCF reached a larger part of the catalog while retrieving fewer hidden positives.',
        'In a separate Course study, the silhouette criterion selected 12 catalog clusters among 4, 8 and 12. The sampled silhouette was near 0.05, and recognizable metadata themes coexisted with considerable overlap. A versioned local serving adapter reproduced 41,020 saved seed-42 rankings. These results characterize recovery of historical reviews under a fixed protocol and motivate further evaluation on independently collected users.']:
        d.add_paragraph(s)
    p=d.add_paragraph();p.add_run('Keywords. ').bold=True;p.add_run('Data mining, sparse histories, Steam, association rules, clustering, top-K recommendation.')
    lines=source_lines()
    heading(d,'Table of contents',0,True)
    p=d.add_paragraph();fld(p,'TOC '+chr(92)+'o "1-2" '+chr(92)+'h '+chr(92)+'z','Contents')
    heading(d,'Abbreviations and notation',0,True)
    for abbreviation,expansion in [('ARI','Adjusted Rand index'),('BPR','Bayesian Personalized Ranking'),('CF','Collaborative filtering'),('CSR','Compressed sparse row'),('EDA','Exploratory data analysis'),('ILD','Intra-list diversity'),('MMR','Maximal Marginal Relevance'),('NDCG','Normalized discounted cumulative gain'),('SSE','Sum of squared errors'),('TF-IDF','Term frequency–inverse document frequency')]:
        p=d.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_after=Pt(2);p.paragraph_format.line_spacing=1.04
        p.paragraph_format.tab_stops.add_tab_stop(Cm(2.1))
        p.add_run(abbreviation).bold=True;p.add_run('\t'+expansion);style(p,11)
    d.add_paragraph('K is the number of returned games. In K-means, k is the number of clusters. The symbol α denotes a hybrid mixing weight. The symbol λ is local to its equation and denotes either BPR regularization or MMR relevance weight.')
    lists={'fig':[],'tbl':[]}
    for line in lines:
        if line.startswith('!fig '):lists['fig'].append(line.split('|',1)[1])
        if line.startswith('!table '):lists['tbl'].append(line[7:])
        if line.startswith('!data '):lists['tbl'].append(data_table(line[6:])[0])
    for k,title in [('fig','List of figures'),('tbl','List of tables')]:
        heading(d,title,0,k=='tbl')
        for i,s in enumerate(lists[k],1):
            s=re.sub(r'\s*\[P[^\]]+\]','',s).rstrip('.')
            if k=='fig':s=s.split('. ')[0]
            indexline(d,('Figure ' if k=='fig' else 'Table ')+str(i)+'. '+s,k+str(i),1)
    section(d,False)
    ix=0;nt=nf=nc=0
    while ix<len(lines):
        line=lines[ix];ix+=1
        if line.startswith('# '):
            p=heading(d,line[2:],1,nc>0);nc+=1
        elif line.startswith('~ '):heading(d,line[2:],2,True)
        elif line.startswith('## '):heading(d,line[3:],2)
        elif line.startswith('!table ') or line.startswith('!data '):
            if line.startswith('!table '):
                title=line[7:];rows=[]
                while ix<len(lines) and lines[ix].startswith('|'):
                    rows.append([v.strip() for v in lines[ix].strip('|').split('|')]);ix+=1
            else:title,rows=data_table(line[6:])
            nt+=1;cap(d,'Table '+str(nt)+'. '+title,'tbl'+str(nt),100+nt,True);grid(d,rows)
        elif line.startswith('!fig '):
            key,title=line[5:].split('|',1);nf+=1
            path=(OUT/'figures'/f'{key}.png' if key in ('transformation','history') else F3/'report/quality.png' if key=='quality' else FIGS/(key+'.png'))
            p=d.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.keep_with_next=True;p.paragraph_format.space_after=Pt(0)
            with Image.open(path) as im:w,h=im.size
            width=min(16,9.4*w/h)
            shape=p.add_run().add_picture(str(path),width=Cm(width));shape._inline.docPr.set('descr',title)
            cap(d,'Figure '+str(nf)+'. '+title,'fig'+str(nf),200+nf,False)
        elif line.startswith('!eq '):
            p=d.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;r=p.add_run(line[4:]);r.italic=True
            p.paragraph_format.space_before=Pt(4);p.paragraph_format.space_after=Pt(8)
        elif line=='!references':
            for n,(s,label,url) in enumerate(REFS,1):
                p=d.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_after=Pt(5);p.paragraph_format.line_spacing=1.04
                p.paragraph_format.left_indent=Cm(0.9);p.paragraph_format.first_line_indent=Cm(-0.9)
                r=p.add_run(f'[{n}]   '+s+' ');r.font.size=Pt(10.8)
                linked(p,'doi:'+url.split('doi.org/',1)[1] if 'doi.org/' in url else label,url)
        else:
            assert not line.startswith(('!','|')),line
            d.add_paragraph(line)
    d.save(DOC)
    print(f'{DOC.name}: {nc} chapter/appendix headings, {nf} figures, {nt} captioned tables, {len(REFS)} external references.')
if __name__=='__main__':
    main()
