import fitz,json
from pathlib import Path
doc=fitz.open()
caps=json.load(open('captions.json'))
tex=['% Requires graphicx. Place alongside the figure PDFs.']
md=[]
toc=[]
for i in ['1','2','3','4','5','6','7','8','S1','S2']:
 title,body=caps[i]
 body=body.replace('same 20 V2 seed pairs','same 20 monitoring seed pairs').replace('reference three-RA allocation','reference allocation of three random-access resource units').replace('Use the paired contrasts for inference between rules.', 'The intervals describe each configuration separately.').replace('not a utility standard','not an industry standard')
 if i=='3':body='A, W and N denote acquired, withheld and omitted reports, respectively. '+body
 if i=='5':body=body.replace('Freshness and','Freshness (sample age at most 40 ms) and')
 if i=='7':body=body.replace('Freshness uses','Freshness (sample age at most 40 ms) uses')
 w,h=(680,1030) if i=='1' else (800,910) if i=='2' else (850,620) if i=='8' else (850,560)
 p=doc.new_page(width=w,height=h)
 toc.append([1,'Figure '+i+'   '+title,len(doc)])
 p.insert_text((31,27),'IJEPES-D-26-05787     /     '+('SUPPLEMENTARY ' if 'S' in i else '')+'FIGURE '+i,fontsize=10,fontname='hebo',color=(.02,.38,.40))
 p.insert_text((30,54),title,fontsize=18,fontname='hebo',color=(.07,.18,.28))
 s=fitz.open('Fig_'+i+'.pdf')
 p.show_pdf_page(fitz.Rect(26,66,w-26,h-108),s,0)
 p.draw_line((30,h-99),(w-30,h-99),width=.65,color=(.55,.71,.74))
 assert p.insert_textbox((31,h-88,w-31,h-8),body,fontsize=11.5,lineheight=1.27,color=(.14,.23,.30))>=0
 md.append('## Figure '+i+'. '+title+'\n\n'+body)
 if i=='S1':tex.append(r'% Start supplementary figures here. Use at the end of the document.'+'\n'+r'\clearpage\setcounter{figure}{0}\renewcommand{\thefigure}{S\arabic{figure}}')
 cap=title+(' ' if title.endswith('?') else '. ')+body
 tex.append(r'\begin{figure*}[!htbp]\centering\includegraphics[width=\linewidth,height=0.80\textheight,keepaspectratio]{Fig_'+i+r'.pdf}\caption{'+cap.replace('%',r'\%')+r'}\label{fig:uora-'+i+r'}\end{figure*}')
doc.set_toc(toc)
doc.save('IJEPES_Figure_Review_Final.pdf',garbage=4,deflate=True)
Path('Figure_commands.tex').write_text('\n\n'.join(tex)+'\n')
Path('Captions.md').write_text('\n\n'.join(md)+'\n')
