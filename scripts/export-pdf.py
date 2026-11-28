#!/usr/bin/env python3
"""Student handout. Run with: uv run --with reportlab --with pypdf python scripts/export-pdf.py"""
from pathlib import Path
import json, statistics
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Flowable, Preformatted
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/pdf/Memoria_virtual_Electron_Rust_Eskiu.pdf'
REPO='https://github.com/doranteseduardo/memoria-lab'
WEB='https://memoria-lab-ssyso.doranteseduardo.chatgpt.site'
DISCORD='https://www.youtube.com/watch?v=zgdPbgWaobQ'
data=json.loads((ROOT/'artifacts/benchmark.json').read_text())
year,month,day=map(int,data['createdAt'][:10].split('-'))
months=['enero','febrero','marzo','abril','mayo','junio','julio','agosto','septiembre','octubre','noviembre','diciembre']
measurement_date=f'{day} de {months[month-1]} de {year}'
FONT=Path('/System/Library/Fonts/Supplemental')
pdfmetrics.registerFont(TTFont('Body',str(FONT/'Arial.ttf')))
pdfmetrics.registerFont(TTFont('BodyBold',str(FONT/'Arial Bold.ttf')))
pdfmetrics.registerFontFamily('Body',normal='Body',bold='BodyBold',italic='Body',boldItalic='BodyBold')
INK=colors.HexColor('#193542');TEAL=colors.HexColor('#12675c');MUTED=colors.HexColor('#506875');PALE=colors.HexColor('#edf4f5');LINE=colors.HexColor('#cfdee3')
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='BodyLab',fontName='Body',fontSize=10.5,leading=15,textColor=INK,spaceAfter=8))
styles.add(ParagraphStyle(name='TitleLab',fontName='BodyBold',fontSize=25,leading=29,textColor=INK,spaceAfter=17))
styles.add(ParagraphStyle(name='HeadLab',fontName='BodyBold',fontSize=14,leading=18,textColor=TEAL,spaceBefore=13,spaceAfter=8,keepWithNext=True))
styles.add(ParagraphStyle(name='SmallLab',fontName='Body',fontSize=9,leading=12.5,textColor=MUTED,spaceAfter=7))
styles.add(ParagraphStyle(name='CellLab',fontName='Body',fontSize=9.5,leading=13,textColor=INK))
styles.add(ParagraphStyle(name='CodeLab',fontName='Courier',fontSize=8.7,leading=12,textColor=INK))
W=A4[0]-92
story=[]
def p(text,style='BodyLab'):return Paragraph(text,styles[style])
def add(text,style='BodyLab'):story.append(p(text,style))
def h(text):add(text,'HeadLab')
def title(text):add(text,'TitleLab')
def table(rows,widths,header=True):
    content=[[p(str(x),'CellLab') for x in row] for row in rows]
    t=Table(content,colWidths=widths,hAlign='LEFT',repeatRows=1 if header else 0)
    rules=[('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),9),('RIGHTPADDING',(0,0),(-1,-1),9),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),('LINEBELOW',(0,0),(-1,-1),.5,LINE)]
    if header:rules += [('BACKGROUND',(0,0),(-1,0),PALE)]
    t.setStyle(TableStyle(rules));story.append(t);story.append(Spacer(1,9))
def note(text):
    t=Table([[p(text,'SmallLab')]],colWidths=[W]);t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),PALE),('LEFTPADDING',(0,0),(-1,-1),12),('RIGHTPADDING',(0,0),(-1,-1),12),('TOPPADDING',(0,0),(-1,-1),10),('BOTTOMPADDING',(0,0),(-1,-1),5)]));story.append(t);story.append(Spacer(1,7))
def link(url,label=None):return f'<link href="{escape(url)}" color="#12675c"><u>{escape(label or url)}</u></link>'
class MemoryDiagram(Flowable):
    def __init__(self):super().__init__();self.width=W;self.height=135
    def draw(self):
        c=self.canv;c.setFont('BodyBold',9);c.setFillColor(MUTED);c.drawString(0,123,'ESPACIO VIRTUAL');c.drawString(0,36,'RAM')
        box=47;gap=12;start=12
        resident=[1,3,6]
        for i in range(8):
            x=start+i*(box+gap);c.setStrokeColor(TEAL if i in resident else LINE);c.setFillColor(colors.HexColor('#deeee7') if i in resident else colors.white);c.roundRect(x,82,box,27,4,fill=1,stroke=1);c.setFillColor(INK);c.setFont('BodyBold',11);c.drawCentredString(x+box/2,91,f'P{i}')
        for frame,page in enumerate(resident):
            x=75+frame*160;c.setStrokeColor(TEAL);c.setFillColor(colors.HexColor('#deeee7'));c.roundRect(x,12,100,29,4,fill=1,stroke=1);c.setFont('BodyBold',10);c.setFillColor(INK);c.drawCentredString(x+50,23,f'M{frame}: P{page}')
            vx=start+page*(box+gap)+box/2;px=x+50;c.setStrokeColor(TEAL);c.setLineWidth(.8);c.line(vx,81,px,43);c.line(px,43,px-3,48);c.line(px,43,px+3,48)
        c.setLineWidth(.5)
# Page 1
title('Memoria virtual<br/>y gestión de memoria')
add('Observa cómo se relacionan las direcciones de un proceso con la RAM y compara una app Electron con dos versiones nativas.')
add('<b>Código y apps:</b> '+link(REPO),'SmallLab')
add('El repositorio es privado; necesitas permiso para acceder.','SmallLab')
h('Páginas, marcos y residencia')
add('Cada proceso utiliza un espacio de direcciones virtuales. Una <b>página</b> pertenece a ese espacio; un <b>marco</b> es un bloque de memoria física donde puede alojarse. La paginación por demanda carga las páginas cuando se necesitan.')
story.append(MemoryDiagram())
add('En este ejemplo, solo P1, P3 y P6 están residentes. Tener ocho páginas virtuales no exige ocupar ocho marcos al mismo tiempo.','SmallLab')
h('Qué ocurre cuando falta una página')
add('El acceso puede producir un fallo de página. El núcleo valida el acceso, encuentra un marco libre o elige una víctima, recupera los datos si hace falta, actualiza la tabla de páginas y reintenta la instrucción.')
add('<b>Fallo menor:</b> se resuelve sin leer del almacenamiento secundario. <b>Fallo mayor:</b> requiere E/S para recuperar la página.')
h('La TLB guarda traducciones')
add('La TLB es una caché de traducciones recientes. Puede fallar aunque la página ya esté en RAM. En ese caso se consulta la tabla de páginas sin tener que cargar la página desde almacenamiento.')
note('<b>Tiempo de acceso efectivo:</b> con TLB de 10 ns, RAM de 100 ns y 98 % de aciertos:<br/><b>TAE = 0.98 × 110 + 0.02 × 210 = 112 ns</b><br/>Se supone una consulta adicional a RAM al fallar la TLB y ningún fallo de página.')
story.append(PageBreak())
# Page 2
title('Electron, Rust y Eskiu')
add('Las tres apps hacen el mismo ejercicio. Lo que cambia es cómo se ejecutan y cómo dibujan su interfaz.')
table([['Versión','Interfaz y componentes'],['Electron','HTML, CSS y JavaScript sobre Chromium, Node y V8. Un módulo Node-API permite usar mmap.'],['Rust','Motor compilado e interfaz nativa AppKit mediante C ABI.'],['Eskiu','Motor compilado y el mismo host AppKit utilizado por Rust.']],[85,W-85])
h('Resultados en reposo')
rows=[['Versión','RSS mediano','Rango de RSS','Procesos']]
for e in ['Electron','Rust','Eskiu']:
    r=[r for r in data['runs'] if r['engine']==e and r['stage']=='idle'];v=[r['rssGroupMiBMedian'] for r in r]
    rows.append([e,f'{statistics.median(v):.2f} MiB',f'{min(v):.2f} a {max(v):.2f} MiB',str(max(len(x['processes']) for x in r))])
table(rows,[85,100,210,W-395])
add(f'Apple M4 Pro, 24 GiB RAM, macOS 27.2.1. Seis lanzamientos por versión y cinco muestras por etapa. Datos del {measurement_date}.','SmallLab')
add('RSS suma la memoria residente de los procesos de cada app. Puede contar páginas compartidas varias veces. Estas mediciones describen este programa y este equipo.')
add('En las apps nativas se desactivó el halo azul del campo de texto: sus buffers gráficos hacían variar la medición. La edición y la selección siguen disponibles. Rust y Eskiu obtienen resultados muy próximos.')
h('El mismo patrón de escritura')
add('Estos fragmentos escriben un byte por página del SO. Las variables y las comprobaciones completas están en el repositorio.','SmallLab')
eskiu='''int64 i = 0;
while (i < target) {
    base[i] =
        (uint8)(i / page % 251 + 1);
    i = i + page;
}'''
rust='''for i in (0..target).step_by(page) {
    unsafe {
        ptr::write_volatile(
            self.base.cast::<u8>().add(i),
            (i / page % 251 + 1) as u8);
    }
}'''
t=Table([[p('<b>Eskiu</b>','CellLab'),p('<b>Rust</b>','CellLab')],[Preformatted(eskiu,styles['CodeLab']),Preformatted(rust,styles['CodeLab'])]],colWidths=[W/2,W/2],hAlign='LEFT');t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),PALE),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),10),('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),9)]));story.append(t)
story.append(Spacer(1,10))
add('Al sustituir Electron por controles nativos cambian el lenguaje, la interfaz y el runtime. Una mejora de memoria no se puede atribuir únicamente al nombre del lenguaje.')
add('Discord anunció en noviembre de 2026 que está reconstruyendo su cliente en Rust para retirar Electron y React Native. Ese cambio de arquitectura motivó esta comparación.','SmallLab')
story.append(PageBreak())
# Page 3
title('Políticas de reemplazo')
add('Cuando llega una página y todos los marcos están ocupados, la política decide cuál retirar.')
table([['Política','Criterio'],['FIFO','Retira la página que entró primero.'],['LRU','Retira la menos recientemente utilizada. Actualiza el último uso también en los aciertos.'],['Óptimo','Retira la que volverá a usarse más lejos en el futuro. Sirve como referencia teórica.'],['Reloj','Recorre los marcos y da una segunda oportunidad a las páginas cuyo bit de referencia está en 1.']],[85,W-85])
h('Sigue una traza con tres marcos')
add('<b>Referencias:</b> 1, 2, 3, 1, 4, 2, 5')
trace=[['Acceso','FIFO: marcos','Resultado','LRU: marcos','Resultado'],['1','1, -, -','Fallo','1, -, -','Fallo'],['2','1, 2, -','Fallo','1, 2, -','Fallo'],['3','1, 2, 3','Fallo','1, 2, 3','Fallo'],['1','1, 2, 3','Acierto','1, 2, 3','Acierto'],['4','4, 2, 3','Sale 1','1, 4, 3','Sale 2'],['2','4, 2, 3','Acierto','1, 4, 2','Sale 3'],['5','4, 5, 3','Sale 2','5, 4, 2','Sale 1']]
table(trace,[53,115,80,115,W-363])
note('<b>Totales correctos:</b> FIFO 5 fallos, LRU 6 y Óptimo 5. La tabla de la página 2 del material original intercambia los resultados de FIFO y LRU.')
h('Anomalía de Belady')
add('<b>Referencias:</b> 1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5')
table([['Política','3 marcos','4 marcos'],['FIFO','9 fallos','10 fallos'],['LRU','10 fallos','8 fallos'],['Óptimo','7 fallos','6 fallos']],[W/3]*3)
add('Con FIFO, esta cadena produce más fallos al aumentar los marcos. Esa es la anomalía de Belady. Explica qué reemplazos cambian al pasar de tres a cuatro marcos.')
story.append(PageBreak())
# Page 4
title('Localidad y práctica')
h('Conjunto de trabajo e hiperpaginación')
add('El conjunto de trabajo reúne las páginas utilizadas durante una ventana reciente. Si excede persistentemente los marcos disponibles, el sistema puede dedicar demasiado tiempo a recuperar páginas y poco tiempo al trabajo útil.')
add('Puede responder asignando más marcos, reduciendo los procesos activos o suspendiendo alguno. Para detectar hiperpaginación real también hacen falta mediciones de tiempo y E/S.')
h('Archivos mapeados')
add('mmap incorpora un archivo al espacio virtual del proceso. El SO gestiona la carga de las páginas accedidas. Así puedes trabajar por partes con un archivo mayor que la RAM disponible.')
add('Mapear un archivo de 20 GB no significa cargarlo completo en RAM. El patrón de acceso, la localidad y la lectura anticipada influyen en el resultado.')
h('Prueba las apps')
steps=[
'Abre una versión y anota su consumo en reposo. Para comparar todos los procesos, utiliza el benchmark del repositorio.',
'En Memoria real, reserva 64 MiB. Predice cuánta memoria estará residente y después compruébalo.',
'Escribe el 25 % y después el 100 %. Anota la residencia de la región y el RSS del proceso: son medidas distintas.',
'Libera la región. Repite en las otras versiones y explica qué cambió.']
for i,text in enumerate(steps,1):add(f'<b>{i}.</b> {text}')
add('Las apps nativas se compilan para macOS. El simulador web puede usarse desde otros sistemas. La región tiene un límite de 256 MiB. El archivo temporal es disperso y privado; escribirlo utiliza copy-on-write.','SmallLab')
h('Resuelve y comprueba')
add('Aplica FIFO, LRU y Óptimo a la cadena de Belady, primero con tres marcos y después con cuatro. Entrega las seis trazas, una tabla de totales y media cuartilla de conclusiones.')
add('Explica cada reemplazo, por qué FIFO puede empeorar al añadir un marco y cómo se relaciona el conjunto de trabajo con la memoria disponible.')
add('<b>Simulador:</b> '+link(WEB,'Abrir la web del ejercicio'),'SmallLab')
add('<b>Repositorio:</b> '+link(REPO),'SmallLab')
add('<b>Fuentes:</b> material de clase «Clase conversacional - Software de Sistemas y Sistemas Operativos»; datos del benchmark incluidos en el repositorio; '+link(DISCORD,'anuncio oficial de Discord sobre Project Phoenix')+' (10 de noviembre de 2026).','SmallLab')
def footer(canvas,doc):
    canvas.setStrokeColor(LINE);canvas.setLineWidth(.5);canvas.line(46,34,A4[0]-46,34);canvas.setFont('Body',8);canvas.setFillColor(MUTED);canvas.drawRightString(A4[0]-46,22,str(doc.page))
OUT.parent.mkdir(parents=True,exist_ok=True)
doc=SimpleDocTemplate(str(OUT),pagesize=A4,rightMargin=46,leftMargin=46,topMargin=42,bottomMargin=46,title='Memoria virtual y gestión de memoria',author='Eduardo Dorantes',subject='Electron, Rust y Eskiu: conceptos, resultados y ejercicios')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
reader=PdfReader(OUT)
assert len(reader.pages)==4,f'Expected 4 pages, got {len(reader.pages)}'
links=[a.get_object().get('/A',{}).get('/URI') for page in reader.pages for a in page.get('/Annots',[])]
assert REPO in links,links
text='\n'.join(page.extract_text() for page in reader.pages)
for engine in ['Electron','Rust','Eskiu']:
    values=[r['rssGroupMiBMedian'] for r in data['runs'] if r['engine']==engine and r['stage']=='idle']
    assert f'{statistics.median(values):.2f}' in text
assert 'FIFO' in text and 'LRU' in text
assert not any(c in text for c in ['·','—','–'])
print(f'{OUT}\n{len(reader.pages)} pages, {len(links)} clickable links. Repository URL verified.')
