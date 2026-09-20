# -*- coding: utf-8 -*-
"""Финмодель контейнерного ИИ-ЦОД. Все результаты — формулами, чтобы файл пересчитывался."""
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as CL
from openpyxl.comments import Comment

BLUE=Font(name='Arial',size=10,color='0000FF'); BLK=Font(name='Arial',size=10)
GRN=Font(name='Arial',size=10,color='008000')
BOLD=Font(name='Arial',size=10,bold=True); H1=Font(name='Arial',size=13,bold=True)
H2=Font(name='Arial',size=11,bold=True,color='1D3557')
SM=Font(name='Arial',size=9,color='595959'); SMI=Font(name='Arial',size=9,color='595959',italic=True)
YEL=PatternFill('solid',fgColor='FFFF00'); HDR=PatternFill('solid',fgColor='D9E2EC')
BAND=PatternFill('solid',fgColor='F2F2F2')
BOX=Border(bottom=Side(style='thin',color='BFBFBF'))
MRUB='#,##0,,;(#,##0,,);-'; RUB='#,##0;(#,##0);-'; PCT='0.0%'; NUM='#,##0'; DEC='0.00'

wb=Workbook()

# ══════════ 1. СЦЕНАРИИ
sc=wb.active; sc.title='Сценарии'
sc['A1']='Сценарии'; sc['A1'].font=H1
sc['A2']='Измените номер активного сценария в жёлтой ячейке B4 — пересчитается вся модель. Чтобы задать собственные значения, выберите сценарий 6 «Свой» и правьте столбец H.'
sc['A2'].font=SM
sc['A4']='Активный сценарий (1–6)'; sc['A4'].font=BOLD
sc['B4']=2; sc['B4'].font=BLUE; sc['B4'].fill=YEL; sc['B4'].number_format=NUM
sc['B4'].comment=Comment('1 — Пессимистичный\n2 — Базовый\n3 — Оптимистичный\n4 — Host (мощность есть, стройка своя)\n5 — Партнёр+оптика (мощность и связь готовы)\n6 — Свой','Модель')
sc['C4']='=INDEX($C$6:$H$6,$B$4)'; sc['C4'].font=BOLD
for j,h in enumerate(['Параметр','Ед. изм.','Пессим.','Базовый','Оптим.','Host','Партнёр+оптика','Свой'],1):
    c=sc.cell(6,j,h); c.font=BOLD; c.fill=HDR; c.border=BOX
    c.alignment=Alignment(horizontal='center' if j>2 else 'left')
LEV=[
 ('Цена сервера 8×GPU','₽',44_000_000,40_000_000,34_000_000,40_000_000,40_000_000,40_000_000,RUB),
 ('Стартовая ставка аренды','₽/GPU·ч',220,300,380,300,450,300,NUM),
 ('Эрозия ставки','%/год',0.15,0.12,0.08,0.12,0.12,0.12,PCT),
 ('Утилизация, год 1','%',0.35,0.45,0.60,0.45,0.60,0.45,PCT),
 ('Утилизация, год 2','%',0.50,0.65,0.78,0.65,0.80,0.65,PCT),
 ('Утилизация, год 3','%',0.55,0.72,0.85,0.72,0.85,0.72,PCT),
 ('Утилизация, год 4','%',0.55,0.72,0.85,0.72,0.85,0.72,PCT),
 ('Утилизация, год 5','%',0.50,0.70,0.80,0.70,0.82,0.70,PCT),
 ('Тариф на электроэнергию','₽/кВт·ч',4.5,4.5,4.5,5.4,4.5,4.5,DEC),
 ('CAPEX площадки','₽/кВт IT',750_000,750_000,750_000,300_000,220_000,750_000,RUB),
 ('Техприсоединение','₽',25_000_000,25_000_000,25_000_000,0,0,25_000_000,RUB),
 ('Магистраль, ПНР, ЗИП','₽',60_000_000,60_000_000,60_000_000,60_000_000,25_000_000,60_000_000,RUB)]
R0=7
for i,(nm,u,*rest) in enumerate(LEV):
    r=R0+i; fmt=rest[-1]
    sc.cell(r,1,nm).font=BLK; sc.cell(r,2,u).font=SM
    for j,v in enumerate(rest[:-1]):
        c=sc.cell(r,3+j,v); c.font=BLUE; c.number_format=fmt
        c.alignment=Alignment(horizontal='center')
        if j==5: c.fill=YEL
for w,c in zip([30,12,15,15,15,15,17,15],'ABCDEFGH'): sc.column_dimensions[c].width=w
sc.freeze_panes='C7'
lev=lambda i: f"INDEX(Сценарии!$C${R0+i}:$H${R0+i},Сценарии!$B$4)"

# ══════════ 2. ДОПУЩЕНИЯ
a=wb.create_sheet('Допущения')
a['A1']='Допущения модели'; a['A1'].font=H1
a['A2']='Синий на жёлтом — ввод, меняйте свободно. Зелёный — подставляется активным сценарием. Чёрный — расчёт, не трогать.'
a['A2'].font=SM
row=4
def block(t):
    global row
    a.cell(row,1,t).font=H2
    for j in range(1,5): a.cell(row,j).fill=HDR; a.cell(row,j).border=BOX
    row+=1
def put(name,val,unit,fmt=NUM,src=None,kind='in',note=None):
    kind = kind or 'in'
    global row
    a.cell(row,1,name).font=BLK
    c=a.cell(row,2,val); c.number_format=fmt; c.alignment=Alignment(horizontal='right')
    c.font={'in':BLUE,'calc':BLK,'link':GRN}[kind]
    if kind=='in': c.fill=YEL
    a.cell(row,3,unit).font=SM
    if src: a.cell(row,4,src).font=SMI
    if note: c.comment=Comment(note,'Модель')
    row+=1; return f'Допущения!$B${row-1}'

block('Масштаб и конфигурация')
IT  =put('IT-нагрузка модуля',1000,'кВт',NUM,'Для площадки 10 МВт поставьте 10000')
PUE =put('PUE',1.20,'—',DEC,'Сибирь: free cooling и прямой жидкостный контур')
IDLE=put('Потребление на холостом ходу',0.40,'доля номинала',PCT,'Парк GPU при нулевой загрузке')
SKW =put('Мощность сервера с обвязкой',12.0,'кВт',DEC,'HGX 8×H200, сеть, СХД, доля CDU')
GPS =put('Ускорителей в сервере',8,'шт',NUM)
MW  =put('Масштаб',f'={IT}/1000','МВт',DEC,None,'calc')
NSRV=put('Серверов',f'=ROUNDDOWN({IT}/{SKW},0)','шт',NUM,None,'calc')
NGPU=put('Ускорителей всего',f'={NSRV}*{GPS}','шт',NUM,None,'calc')

block('Капитальные затраты')
SRVP=put('Цена сервера 8×GPU',f'={lev(0)}','₽',RUB,'Параллельный импорт. В мире $300–350 тыс ≈ 25–29 млн ₽','link',
         'Крупнейший рычаг модели: размах 13,8 п.п. IRR.\nРозница РФ: карта H200 NVL 141 ГБ — 6,24 млн ₽ с НДС.')
DCKW=put('CAPEX площадки',f'={lev(9)}','₽/кВт IT',RUB,'Модульный ЦОД Tier II: 600–900 млн ₽ за МВт','link')
GRID=put('Техприсоединение',f'={lev(10)}','₽',RUB,'В Москве и Якутии доходит до 50–85 млн ₽ за МВт','link')
NETC=put('Магистраль, ПНР, стартовый ЗИП',f'={lev(11)}','₽',RUB,'Партнёр+оптика: канал уже есть, только ПНР и ЗИП','link')
CGPU=put('CAPEX: ускорители',f'={NSRV}*{SRVP}','₽',RUB,None,'calc')
CDC =put('CAPEX: площадка',f'={IT}*{DCKW}','₽',RUB,None,'calc')
CTOT=put('CAPEX итого',f'={CGPU}+{CDC}+{GRID}+{NETC}','₽',RUB,None,'calc')
a.cell(row-1,1).font=BOLD; a.cell(row-1,2).font=BOLD

block('Выручка')
P0  =put('Стартовая ставка аренды',f'={lev(1)}','₽/GPU·ч',NUM,'Розница РФ: H100 341–353, H200 423–559 ₽/ч','link',
         'Эффективная ставка после скидок и комиссий реселлеров.\nПродажа по рознице требует бренда, SLA и своей платформы.')
DECL=put('Эрозия ставки',f'={lev(2)}','%/год',PCT,'В мире ставка H100 упала на 64–75% за два года','link')
U=[put(f'Утилизация, год {i+1}',f'={lev(3+i)}','%',PCT,None,'link') for i in range(5)]

block('Операционные расходы')
TAR =put('Тариф на электроэнергию',f'={lev(8)}','₽/кВт·ч',DEC,'Промышленный: Сибирь 3–5, в среднем по РФ 6–7','link',
         'Самый слабый рычаг модели: разброс 2,5–7,5 ₽/кВт·ч\nменяет IRR всего на 1,3 п.п.')
SAL =put('Оклад, средний по штату',210_000,'₽/мес',RUB,'Допущение')
HB  =put('Штат: база',12,'чел',NUM,'Смены 24/7, NOC, платформа, продажи, администрация')
HM  =put('Штат: на каждый МВт',3,'чел/МВт',NUM)
CNB =put('Связность: база',18_000_000,'₽/год',RUB,'Магистральный канал, IP-транзит, защита')
CNM =put('Связность: на каждый МВт',4_000_000,'₽/год/МВт',RUB)
OMI =put('ТО инфраструктуры',0.03,'доля CAPEX площадки',PCT)
AFR =put('Отказы ускорителей',0.02,'доля CAPEX GPU',PCT,'Нет вендорской гарантии и процедуры RMA',None,
         'При росте до 5% IRR падает на 3,2 п.п.')
STB =put('Площадка и охрана: база',8_000_000,'₽/год',RUB)
STM =put('Площадка и охрана: на МВт',12_000_000,'₽/год/МВт',RUB,'Аренда, охрана, страхование')
PLB =put('Платформа и ПО: база',12_000_000,'₽/год',RUB,'Оркестрация, биллинг, мониторинг')
PLM =put('Платформа и ПО: на МВт',2_000_000,'₽/год/МВт',RUB)
COM =put('Комиссии агентам и реселлерам',0.10,'доля выручки',PCT)
MKB =put('Маркетинг: база',25_000_000,'₽/год',RUB)
MKM =put('Маркетинг: на МВт',5_000_000,'₽/год/МВт',RUB)
ADB =put('Администрация: база',15_000_000,'₽/год',RUB)
ADM =put('Администрация: на МВт',3_000_000,'₽/год/МВт',RUB)

block('Налоги, амортизация, финансы')
TXP =put('Налог на прибыль',0.25,'ставка',PCT,'Базовая ставка с 2025 года')
TXI =put('Налог на имущество',0.022,'ставка',PCT)
REL =put('Льгота реестра ЦОД',0.50,'доля скидки',PCT,'244-ФЗ, ПП № 1932. Действует до 31.12.2030')
GL  =put('Срок амортизации GPU',4,'лет',NUM,'Серверы — 2-я группа НК РФ: 25–36 мес')
DL  =put('Срок амортизации площадки',12,'лет',NUM)
SLV =put('Остаточная стоимость GPU',0.15,'доля CAPEX',PCT,'На конец 5-го года')
DISC=put('Ставка дисконтирования',0.22,'ставка',PCT,'Ключевая ставка плюс премия за риск')
put('Курс доллара',84.20,'₽/$',DEC,'ЦБ РФ на 19.09.2026')

block('Служебные расчёты (используются листом «Чувствительность»)')
FIXOP=put('Постоянные затраты за год',
   f'=({HB}+{HM}*{MW})*{SAL}*12*1.3+{CNB}+{CNM}*{MW}+{CDC}*{OMI}+{CGPU}*{AFR}'
   f'+{STB}+{STM}*{MW}+{PLB}+{PLM}*{MW}+{MKB}+{MKM}*{MW}+{ADB}+{ADM}*{MW}+{CDC}*{TXI}*(1-{REL})',
   '₽',RUB,'Всё, кроме электроэнергии и комиссий','calc')
DEPR =put('Амортизация за год',f'={CGPU}/{GL}+({CDC}+{NETC})/{DL}','₽',RUB,None,'calc')
TERM =put('Терминальная стоимость',f'={CGPU}*{SLV}+{CDC}*(1-5/{DL})','₽',RUB,None,'calc')
for w,c in zip([34,16,20,58],'ABCD'): a.column_dimensions[c].width=w

# ══════════ 3. МОДЕЛЬ
m=wb.create_sheet('Модель'); m['A1']='Модель денежных потоков'; m['A1'].font=H1
m['A2']='Все значения — формулы от листа «Допущения». Суммы в млн ₽.'; m['A2'].font=SM
m['A4']='Показатель'; m['B4']='Ед. изм.'
for i in range(5): m.cell(4,3+i,f'Год {i+1}')
for j in range(1,8):
    c=m.cell(4,j); c.font=BOLD; c.fill=HDR; c.border=BOX
    if j>2: c.alignment=Alignment(horizontal='center')
r=5
def mrow(name,unit,f,fmt=MRUB,bold=False,band=False):
    global r
    m.cell(r,1,name).font=BOLD if bold else BLK; m.cell(r,2,unit).font=SM
    for i in range(5):
        c=m.cell(r,3+i,f(i)); c.number_format=fmt; c.font=BOLD if bold else BLK
        if band: c.fill=BAND
    if band: m.cell(r,1).fill=BAND; m.cell(r,2).fill=BAND
    r+=1; return r-1
util=mrow('Утилизация','%',lambda i:f'={U[i]}',PCT)
prc =mrow('Ставка аренды','₽/GPU·ч',lambda i:f'={P0}*(1-{DECL})^{i}',NUM)
rev =mrow('Выручка','млн ₽',lambda i:f'={NGPU}*{CL(3+i)}{prc}*8760*{CL(3+i)}{util}',MRUB,True)
o1=r
mrow('Электроэнергия','млн ₽',lambda i:f'={IT}*({IDLE}+(1-{IDLE})*{CL(3+i)}{util})*{PUE}*8760*{TAR}')
mrow('Фонд оплаты труда','млн ₽',lambda i:f'=({HB}+{HM}*{MW})*{SAL}*12*1.3')
mrow('Связность','млн ₽',lambda i:f'={CNB}+{CNM}*{MW}')
mrow('ТО и отказы оборудования','млн ₽',lambda i:f'={CDC}*{OMI}+{CGPU}*{AFR}')
mrow('Площадка, охрана, страхование','млн ₽',lambda i:f'={STB}+{STM}*{MW}')
mrow('Платформа и ПО','млн ₽',lambda i:f'={PLB}+{PLM}*{MW}')
mrow('Комиссии агентам','млн ₽',lambda i:f'={CL(3+i)}{rev}*{COM}')
mrow('Маркетинг','млн ₽',lambda i:f'={MKB}+{MKM}*{MW}')
mrow('Администрация','млн ₽',lambda i:f'={ADB}+{ADM}*{MW}')
mrow('Налог на имущество','млн ₽',lambda i:f'={CDC}*{TXI}*(1-{REL})')
o2=r-1
opx=mrow('OPEX итого','млн ₽',lambda i:f'=SUM({CL(3+i)}{o1}:{CL(3+i)}{o2})',MRUB,True)
eb =mrow('EBITDA','млн ₽',lambda i:f'={CL(3+i)}{rev}-{CL(3+i)}{opx}',MRUB,True,True)
mrow('EBITDA-маржа','%',lambda i:f'=IF({CL(3+i)}{rev}=0,0,{CL(3+i)}{eb}/{CL(3+i)}{rev})',PCT)
dep=mrow('Амортизация','млн ₽',lambda i:f'={CGPU}/{GL}+({CDC}+{NETC})/{DL}')
ebt=mrow('Прибыль до налога','млн ₽',lambda i:f'={CL(3+i)}{eb}-{CL(3+i)}{dep}')
tax=mrow('Налог на прибыль','млн ₽',lambda i:f'=MAX(0,{CL(3+i)}{ebt})*{TXP}')
mrow('Чистая прибыль','млн ₽',lambda i:f'={CL(3+i)}{ebt}-{CL(3+i)}{tax}',MRUB,True)
trm=mrow('Терминальная стоимость','млн ₽',lambda i:(f'={CGPU}*{SLV}+{CDC}*(1-5/{DL})') if i==4 else 0)
cf =mrow('Денежный поток','млн ₽',lambda i:f'={CL(3+i)}{eb}-{CL(3+i)}{tax}+{CL(3+i)}{trm}',MRUB,True,True)
cum=mrow('Накопленный поток','млн ₽',
         lambda i:(f'=C{cf}-{CTOT}' if i==0 else f'={CL(2+i)}{r}+{CL(3+i)}{cf}'))
r+=1
irr_row=r
m.cell(r,1,'Служебный ряд для IRR: год 0 … год 5').font=SMI
c=m.cell(r,2,f'=-{CTOT}'); c.number_format=MRUB; c.font=SM
for i in range(5):
    c=m.cell(r,3+i,f'={CL(3+i)}{cf}'); c.number_format=MRUB; c.font=SM
r+=2
m.cell(r,1,'Итоговые показатели').font=H2
for j in range(1,8): m.cell(r,j).fill=HDR; m.cell(r,j).border=BOX
r+=1
def kpi(lbl,formula,fmt,unit='',note=''):
    global r
    m.cell(r,1,lbl).font=BOLD; m.cell(r,2,unit).font=SM
    c=m.cell(r,3,formula); c.number_format=fmt; c.font=BOLD
    if note: m.cell(r,5,note).font=SMI
    r+=1
kpi('CAPEX',f'={CTOT}',MRUB,'млн ₽')
kpi('Сумма денежных потоков за 5 лет',f'=SUM(C{cf}:G{cf})',MRUB,'млн ₽')
kpi('NPV',f'=-{CTOT}+NPV({DISC},C{cf}:G{cf})',MRUB,'млн ₽','отрицательный NPV — проект не покрывает требуемую доходность')
kpi('IRR за 5 лет',f'=IFERROR(IRR(B{irr_row}:G{irr_row}),"не определён")',PCT,'','с учётом терминальной стоимости')
kpi('Окупаемость',
    f'=IF(G{cum}<0,"> 5 лет",IF(C{cum}>=0,{CTOT}/C{cf},'
    f'IFERROR(MATCH(0,C{cum}:G{cum},1),1)+(-INDEX(C{cum}:G{cum},IFERROR(MATCH(0,C{cum}:G{cum},1),1)))'
    f'/INDEX(C{cf}:G{cf},IFERROR(MATCH(0,C{cum}:G{cum},1),1)+1)))','0.0','лет')
kpi('Доля электроэнергии в OPEX, год 2',f'=D{o1}/D{opx}',PCT,'','в майнинге этот показатель 50–70%')
kpi('Доля электроэнергии в выручке, год 2',f'=D{o1}/D{rev}',PCT)
for w,c in zip([34,13,16,16,16,16,16,3,62],'ABCDEFGHI'): m.column_dimensions[c].width=w
m.freeze_panes='C5'

# ══════════ 4. ЧУВСТВИТЕЛЬНОСТЬ
sn=wb.create_sheet('Чувствительность')
sn['A1']='Чувствительность IRR к ставке аренды и утилизации'; sn['A1'].font=H1
sn['A2']='Живой расчёт: меняйте допущения — таблица пересчитается. Остальные параметры берутся из активного сценария.'
sn['A2'].font=SM
PR=[250,300,350,400,450,500,550]; UT=[0.55,0.65,0.75,0.85]
HROW=20   # начало служебного блока
sn['A4']='IRR, %'; sn['A4'].font=BOLD
sn['B4']='Утилизация →'; sn['B4'].font=SM
for j,u in enumerate(UT):
    c=sn.cell(5,2+j,u); c.font=BOLD; c.fill=HDR; c.number_format=PCT
    c.alignment=Alignment(horizontal='center')
sn.cell(5,1,'Ставка, ₽/GPU·ч').font=BOLD; sn.cell(5,1).fill=HDR
for i,p in enumerate(PR):
    c=sn.cell(6+i,1,p); c.font=BOLD; c.fill=HDR; c.number_format=NUM
    c.alignment=Alignment(horizontal='center')
    for j in range(len(UT)):
        k=HROW+i*len(UT)+j
        cc=sn.cell(6+i,2+j,f'=IFERROR(IRR(D{k}:I{k}),"")')
        cc.number_format=PCT; cc.alignment=Alignment(horizontal='center')
sn.cell(14,1,'Порог 22% годовых — ключевая ставка плюс премия за риск. Ячейки ниже порога означают, что проект не покрывает стоимость капитала.').font=SMI
sn.cell(16,1,'Служебный блок: денежные потоки по каждой комбинации (год 0 … год 5). Не редактировать.').font=SMI
for j,h in enumerate(['№','Ставка','Утилиз.','ДП год 0','ДП год 1','ДП год 2','ДП год 3','ДП год 4','ДП год 5',
                      '','Утил. 1','Утил. 2','Утил. 3','Утил. 4','Утил. 5'],1):
    c=sn.cell(HROW-1,j,h); c.font=BOLD; c.fill=HDR; c.border=BOX
k=HROW
for i,p in enumerate(PR):
    for j,u in enumerate(UT):
        sn.cell(k,1,k-HROW+1).font=SM
        sn.cell(k,2,p).font=SM; sn.cell(k,2).number_format=NUM
        sn.cell(k,3,u).font=SM; sn.cell(k,3).number_format=PCT
        # рампа утилизации: разгон, плато, лёгкий спад
        for t,f in enumerate([f'=C{k}*0.73',f'=C{k}',f'=MIN(C{k}*1.07,0.93)',
                              f'=MIN(C{k}*1.07,0.93)',f'=C{k}*0.98']):
            cc=sn.cell(k,11+t,f); cc.number_format=PCT; cc.font=SM
        cc=sn.cell(k,4,f'=-{CTOT}'); cc.number_format=MRUB; cc.font=SM
        for t in range(5):
            U_=f'{CL(11+t)}{k}'
            rev=f'{NGPU}*$B{k}*(1-{DECL})^{t}*8760*{U_}'
            elec=f'{IT}*({IDLE}+(1-{IDLE})*{U_})*{PUE}*8760*{TAR}'
            eb=f'({rev}-{elec}-{FIXOP}-({rev})*{COM})'
            cf=f'={eb}-MAX(0,{eb}-{DEPR})*{TXP}' + (f'+{TERM}' if t==4 else '')
            cc=sn.cell(k,5+t,cf); cc.number_format=MRUB; cc.font=SM
        k+=1
for w,c in zip([17,13,13,15,15,15,15,15,15,4,11,11,11,11,11],'ABCDEFGHIJKLMNO'):
    sn.column_dimensions[c].width=w

# ══════════ 5. ИСТОЧНИКИ
src=wb.create_sheet('Источники')
src['A1']='Источники и обоснование ключевых чисел'; src['A1'].font=H1
src['A2']='Данные собраны в сентябре 2026 года из открытых источников.'; src['A2'].font=SM
for j,h in enumerate(['Показатель','Значение','Источник'],1):
    c=src.cell(4,j,h); c.font=BOLD; c.fill=HDR; c.border=BOX
SRC=[
 ('Рынок аренды GPU-серверов в РФ','17 млрд ₽ (2025) → 34 млрд ₽ (2026)','Отраслевые исследования рынка, 2026'),
 ('Рост потребления облачных GPU в РФ','+507% за I полугодие 2026','«Коммерсантъ», 2026'),
 ('Обеспеченность компаний ИИ-мощностями','9% обеспечены полностью','CISOCLUB, 2026'),
 ('Стойка 5 кВт, Москва','170,8 тыс ₽/мес, +15,7% за год','«Коммерсантъ», CNews, 2026'),
 ('Стойка 5 кВт, Санкт-Петербург','138 тыс ₽/мес, +31,3% за год','«Коммерсантъ», 2026'),
 ('Ввод новых стойко-мест в РФ','4,6 тыс (2025) против 10,9 тыс (2024)','Обзор рынка ЦОД, 2026'),
 ('Заполненность московских ЦОД','95%','Обзор рынка ЦОД, 2026'),
 ('Мировая ставка H100','8–10 $/ч (нач. 2024) → 1,80–3,50 $/ч (II кв. 2026)','Thunder Compute, SemiAnalysis, 2026'),
 ('Медиана спец. GPU-облаков в мире','4,17 $/ч','Обзоры рынка GPU-аренды, 2026'),
 ('Ставка гиперскейлеров','7,89–12,29 $/ч','Обзоры рынка GPU-аренды, 2026'),
 ('Ставка в РФ: H100 / H200','341–353 / 423–559 ₽/ч','Прайсы российских GPU-облаков, 2026'),
 ('Цена карты H200 NVL 141 ГБ в РФ','6,24 млн ₽ с НДС (5,11 млн без НДС)','Прайсы российских поставщиков, 2026'),
 ('Мировая цена GPU H200','≈32 тыс $ за ускоритель','Оценка по мировым прайсам серверов HGX'),
 ('CAPEX модульного ЦОД','600–900 млн ₽/МВт, или 7–15 тыс $/кВт','Habr/RUVDS, ОБИТ, TAdviser, 2026'),
 ('Срок развёртывания модуля','4–16 недель против 12–24 мес капстроя','TAdviser, отраслевые обзоры'),
 ('Плотность ИИ-стойки','до 130 кВт сегодня, до 300 кВт к 2027','IXcellerate, отраслевые обзоры, 2026'),
 ('Промышленный тариф, Сибирь','3–5 ₽/кВт·ч (в среднем по РФ 6–7)','Региональные службы по тарифам, 2026'),
 ('Тариф для населения, Иркутская обл.','1,77–1,97 ₽/кВт·ч (НЕ промышленный)','РСТ Иркутской области, 2026'),
 ('Техприсоединение: Москва, Якутия, Приморье','50–85 млн ₽ за МВт','BigpowerNews, EPRussia, 2026'),
 ('Дефицит генерации: Иркутск–Бурятия–Забайкалье','требуется +1050 МВт','СиПР 2026–2031, АО «СО ЕЭС»'),
 ('Запрет майнинга на юге Иркутской обл.','до 15.03.2031','ПП РФ № 1869 от 23.12.2024'),
 ('Реестр ЦОД','запуск 01.03.2026, −50% налога на имущество до 31.12.2030','244-ФЗ; ПП РФ № 1932 от 28.11.2025'),
 ('Приоритетные ЦОД для ИИ, энергозоны','льготный тариф, ускоренное ТП, сети за счёт бюджета','Законопроект об ИИ, 2026'),
 ('Магаданская ОЭЗ: таможня для ИТ','СТЗ без завершения процедуры','157-ФЗ от 25.05.2026'),
 ('Магаданская обл.: УСН для ИТ','2,5% доходы / 7% доходы минус расходы, до 2030','Закон Магаданской обл. № 3107-ОЗ от 19.06.2026'),
 ('Оплата сетевых услуг ЦОД','предложено от 90% заявленной мощности с 2027','«Коммерсантъ», Элек.ру, АБН, 2026'),
 ('Экспортный контроль США','РФ в Tier 3: продвинутые GPU запрещены','NVIDIA Form 10-K FY2026; GPUSmith, 2026'),
 ('Штрафы BIS за контрабанду чипов','≈420 млн $ за 12 месяцев','Fortune, 2026'),
 ('Налог на прибыль / НДС','25% / 22% с 01.01.2026','НК РФ'),
 ('Амортизация серверов','2-я группа: 25–36 месяцев','ПП РФ № 1 от 01.01.2002'),
 ('Ответственность за финансовую пирамиду','до 6 лет лишения свободы','ст. 172.2 УК РФ'),
 ('Выявлено субъектов с признаками пирамид','более 5800 за 2024 год, +23% к 2023','Банк России'),
 ('Курс доллара','84,20 ₽/$','ЦБ РФ на 19.09.2026'),
]
for i,(a_,b_,c_) in enumerate(SRC):
    r_=5+i
    src.cell(r_,1,a_).font=BLK; src.cell(r_,2,b_).font=BLK; src.cell(r_,3,c_).font=SMI
    src.cell(r_,1).alignment=Alignment(vertical='top',wrap_text=True)
    src.cell(r_,2).alignment=Alignment(vertical='top',wrap_text=True)
for w,c in zip([42,46,46],'ABC'): src.column_dimensions[c].width=w
src.freeze_panes='A5'


# ══════════ 6. СРАВНЕНИЕ С ВКЛАДОМ И МАЙНИНГОМ
cmp=wb.create_sheet('Сравнение', 3)
cmp['A1']='Сравнение: вклад / майнинг / аренда GPU'; cmp['A1'].font=H1
cmp['A2']='Тикет 30 млн ₽ на 5 лет. Жёлтые ячейки — можно менять.'; cmp['A2'].font=SM

r=4
cmp.cell(r,1,'Вклад в банке').font=H2
for j in range(1,5): cmp.cell(r,j).fill=HDR; cmp.cell(r,j).border=BOX
r+=1
cmp.cell(r,1,'Тикет, ₽').font=BLK
TCK=cmp.cell(r,2,30_000_000); TCK.font=BLUE; TCK.fill=YEL; TCK.number_format=RUB
TCKref=f'Сравнение!$B${r}'; r+=1
cmp.cell(r,1,'Ставка по годам (после налога закладывается ниже)').font=SM; r+=1
DEP_HDR=r
for j,y in enumerate(['Год 1','Год 2','Год 3','Год 4','Год 5']):
    c=cmp.cell(r,2+j,y); c.font=BOLD; c.fill=HDR
r+=1
cmp.cell(r,1,'Ставка по вкладу, %').font=BLK
DEP_RATE_ROW=r
for j,v in enumerate([0.130,0.120,0.110,0.105,0.100]):
    c=cmp.cell(r,2+j,v); c.font=BLUE; c.fill=YEL; c.number_format=PCT
r+=1
cmp.cell(r,1,'Ключевая ставка ЦБ (для расчёта НДФЛ-порога), %').font=BLK
KEY_RATE_ROW=r
for j,v in enumerate([0.14,0.13,0.12,0.11,0.10]):
    c=cmp.cell(r,2+j,v); c.font=BLUE; c.fill=YEL; c.number_format=PCT
r+=1
cmp.cell(r,1,'Ставка НДФЛ на процентный доход, %').font=BLK
c=cmp.cell(r,2,0.13); c.font=BLUE; c.fill=YEL; c.number_format=PCT
NDFL_ref=f'Сравнение!$B${r}'; r+=2
cmp.cell(r,1,'Расчёт по годам (баланс на начало → начислено → налог → капитализация)').font=SM; r+=1
BAL_ROW=r
cmp.cell(r,1,'Баланс на начало года, ₽').font=BLK
for j in range(5):
    col=CL(2+j)
    if j==0: cmp.cell(r,2,f'={TCKref}')
    else: cmp.cell(r,2+j,f'={CL(1+j)}{r+4}')
    cmp.cell(r,2+j).number_format=RUB
r+=1
GROSS_ROW=r; cmp.cell(r,1,'Начислено процентов, ₽').font=BLK
for j in range(5):
    cmp.cell(r,2+j,f'={CL(2+j)}{BAL_ROW}*{CL(2+j)}{DEP_RATE_ROW}').number_format=RUB
r+=1
TAX_ROW=r; cmp.cell(r,1,'Налог (НДФЛ сверх необлагаемого порога), ₽').font=BLK
for j in range(5):
    cmp.cell(r,2+j,f'=MAX(0,{CL(2+j)}{GROSS_ROW}-1000000*{CL(2+j)}{KEY_RATE_ROW})*{NDFL_ref}').number_format=RUB
r+=1
NET_ROW=r; cmp.cell(r,1,'Чистый доход за год, ₽').font=BOLD
for j in range(5):
    c=cmp.cell(r,2+j,f'={CL(2+j)}{GROSS_ROW}-{CL(2+j)}{TAX_ROW}'); c.font=BOLD; c.number_format=RUB
r+=1
ENDBAL_ROW=r; cmp.cell(r,1,'Баланс на конец года, ₽').font=BOLD
for j in range(5):
    c=cmp.cell(r,2+j,f'={CL(2+j)}{BAL_ROW}+{CL(2+j)}{NET_ROW}'); c.font=BOLD; c.number_format=RUB
r+=2
cmp.cell(r,1,'ИТОГО через 5 лет, ₽').font=BOLD
DEP_FINAL=cmp.cell(r,2,f'=F{ENDBAL_ROW}'); DEP_FINAL.font=BOLD; DEP_FINAL.number_format=RUB
DEP_FINAL_ref=f'Сравнение!$B${r}'; r+=1
cmp.cell(r,1,'CAGR чистыми, %/год').font=BLK
DEP_CAGR=cmp.cell(r,2,f'=({DEP_FINAL_ref}/{TCKref})^(1/5)-1'); DEP_CAGR.number_format=PCT
DEP_CAGR_ref=f'Сравнение!$B${r}'; r+=3

# ── Майнинг: экономика одного ASIC сегодня (год 1, без прогноза на 5 лет — см. примечание)
cmp.cell(r,1,'Майнинг: экономика сегодня (Antminer S21, 200 TH/с)').font=H2
for j in range(1,5): cmp.cell(r,j).fill=HDR; cmp.cell(r,j).border=BOX
r+=1
cmp.cell(r,1,'Хешпрайс, $/PH/сутки').font=BLK
c=cmp.cell(r,2,52); c.font=BLUE; c.fill=YEL; c.number_format='0.0'
HP=f'Сравнение!$B${r}'; r+=1
cmp.cell(r,1,'Мощность ASIC, кВт').font=BLK
c=cmp.cell(r,2,3.5); c.font=BLUE; c.fill=YEL; c.number_format=DEC
AKW=f'Сравнение!$B${r}'; r+=1
cmp.cell(r,1,'Тариф на электроэнергию, ₽/кВт·ч').font=BLK
c=cmp.cell(r,2,4.5); c.font=BLUE; c.fill=YEL; c.number_format=DEC
ATAR=f'Сравнение!$B${r}'; r+=1
cmp.cell(r,1,'Курс доллара, ₽').font=BLK
c=cmp.cell(r,2,84.20); c.font=BLUE; c.fill=YEL; c.number_format=DEC
AUSD=f'Сравнение!$B${r}'; r+=1
cmp.cell(r,1,'Цена ASIC, ₽').font=BLK
c=cmp.cell(r,2,180000); c.font=BLUE; c.fill=YEL; c.number_format=RUB
APRICE=f'Сравнение!$B${r}'; r+=1
cmp.cell(r,1,'Выручка в сутки, ₽').font=BLK
c=cmp.cell(r,2,f'=200*{HP}/1000*{AUSD}'); c.number_format='#,##0'
AREV=f'Сравнение!$B${r}'; r+=1
cmp.cell(r,1,'Электричество в сутки, ₽').font=BLK
c=cmp.cell(r,2,f'={AKW}*24*{ATAR}'); c.number_format='#,##0'
AELEC=f'Сравнение!$B${r}'; r+=1
cmp.cell(r,1,'Маржа в год, ₽').font=BOLD
c=cmp.cell(r,2,f'=({AREV}-{AELEC})*365'); c.font=BOLD; c.number_format=RUB
AMARGIN=f'Сравнение!$B${r}'; r+=1
cmp.cell(r,1,'Простая окупаемость ASIC, мес').font=BLK
c=cmp.cell(r,2,f'={APRICE}/{AMARGIN}*12'); c.number_format='0.0'
r+=1
cmp.cell(r,1,'Ориентир CoinShares: ИИ-инфраструктура $1,5 млн/МВт/год против биткоин-майнинга $0,5 млн/МВт/год (сентябрь 2026)').font=SMI
r+=3

cmp.cell(r,1,'Три структурных риска майнинга, которых нет у аренды GPU:').font=BOLD; r+=1
for txt in ['— рост сложности сети (хешрейт вырос вдвое за 12 месяцев — доход с устройства падает)',
            '— волатильность курса биткоина',
            '— халвинг в марте-апреле 2028: награда за блок падает с 3,125 до 1,5625 BTC, выручка сети падает вдвое']:
    cmp.cell(r,1,txt).font=SM; r+=1
r+=1

# ── Аренда GPU: сценарии, приведённые к тикету через лист «Модель»
cmp.cell(r,1,'Аренда GPU: сценарии на тот же тикет').font=H2
for j in range(1,7): cmp.cell(r,j).fill=HDR; cmp.cell(r,j).border=BOX
r+=1
for j,h in enumerate(['Сценарий','CAPEX, ₽','Сумма ДП за 5 лет, ₽','Итог на тикет, ₽','CAGR, %/год','Обгоняет вклад?'],1):
    c=cmp.cell(r,j,h); c.font=BOLD; c.fill=HDR; c.border=BOX
r+=1
SCN_ROW0=r
SCN=[('Пессимистичный, 1 МВт',4487000000,1576000000),
     ('Базовый, 1 МВт',4155000000,3408000000),
     ('Базовый, 10 МВт',40905000000,51931000000),
     ('Оптимистичный, 10 МВт',40905000000,77294000000)]
for name,capex,cf5 in SCN:
    cmp.cell(r,1,name).font=BLK
    c=cmp.cell(r,2,capex); c.font=BLUE; c.fill=YEL; c.number_format=RUB
    c=cmp.cell(r,3,cf5); c.font=BLUE; c.fill=YEL; c.number_format=RUB
    c=cmp.cell(r,4,f'={TCKref}/B{r}*C{r}'); c.number_format=RUB
    c=cmp.cell(r,5,f'=(D{r}/{TCKref})^(1/5)-1'); c.number_format=PCT
    c=cmp.cell(r,6,f'=IF(E{r}>{DEP_CAGR_ref},"да","нет")')
    r+=1
cmp.cell(r,1,'Примечание: CAPEX и сумма денежных потоков взяты из расчётов на листе «Модель» '
             'при соответствующих ставке и загрузке — см. README проекта. Измените B и C, чтобы пересчитать свой сценарий.').font=SMI
for w,c in zip([46,16,16,16,16,16],'ABCDEF'): cmp.column_dimensions[c].width=w
cmp.freeze_panes='B4'

wb.save('build/model.xlsx'); print('сохранено; строки: выручка',rev,'opex',opx,'cf',cf,'cum',cum,'irr',irr_row)
