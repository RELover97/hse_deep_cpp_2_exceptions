#!/usr/bin/env python3
# Воспроизводимые векторные схемы. Зависимость Pillow нужна только для
# измерения текста; сами SVG открываются без Python.
from pathlib import Path
from html import escape
from PIL import ImageFont
ROOT = Path(__file__).resolve().parents[1] / 'images'
ROOT.mkdir(exist_ok=True)
W = 1200
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
COL = {'blue':('#e9f2ff','#3166ac'), 'green':('#e8f5ed','#27774e'), 'amber':('#fff3d8','#946108'), 'red':('#ffeded','#ae3e3e'), 'gray':('#f0f3f7','#64748b'), 'purple':('#f1eafd','#7753aa')}

def wrap(s, width, size=28, bold=False):
    font=ImageFont.truetype(BOLD if bold else FONT, size)
    lines=[]
    for paragraph in s.split('\n'):
        line=''
        for word in paragraph.split():
            test=(line+' '+word).strip()
            if font.getlength(test)>width and line:
                lines.append(line); line=word
            else: line=test
        lines.append(line)
    for l in lines:
        if font.getlength(l)>width+1: raise ValueError(f'line too wide: {l}')
    return lines
class Svg:
    def __init__(self,title,subtitle=''):
        self.parts=[]
        title_size=36
        while len(wrap(title,1116,title_size,True))>1:
            title_size-=1
        self.text(42,50,title,title_size,True,width=1116)
        if subtitle:
            subtitle_size=25
            while len(wrap(subtitle,1116,subtitle_size))>1:
                subtitle_size-=1
            self.text(42,93,subtitle,subtitle_size,width=1116,color='#475569')
    def text(self,x,y,s,size=28,bold=False,width=1000,color='#172b46',center=False):
        lines=wrap(s,width,size,bold)
        for i,l in enumerate(lines):
            self.parts.append(f'<text x="{x}" y="{y+i*(size+9)}" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}" text-anchor="{"middle" if center else "start"}">{escape(l)}</text>')
        return len(lines)*(size+9)
    def rect(self,x,y,w,h,color='gray',r=12):
        a,b=COL[color];self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{a}" stroke="{b}" stroke-width="2"/>')
    def arrow(self,x,y,x2,y2,color='#64748b'):
        self.parts.append(f'<path d="M{x},{y} L{x2},{y2}" stroke="{color}" stroke-width="3" fill="none" marker-end="url(#arrow)"/>')
    def cell(self,x,y,w,h,label,color='blue',size=27):
        self.rect(x,y,w,h,color)
        while True:
            try:
                ls=wrap(label,w-24,size,True)
                height=len(ls)*(size+9)-9
                if height<=h-16: break
            except ValueError:
                pass
            size-=1
            if size<19: raise ValueError(f'cell overflow: {label}')
        self.text(x+w/2,y+(h-height)/2+size*.83,label,size,True,w-24,center=True)
    def note(self,y,s,color='gray'):
        ls=wrap(s,1070,27);h=28+len(ls)*36
        self.rect(42,y,1116,h,color);self.text(64,y+34,s,27,width=1070)
        return y+h+24
    def save(self,name,h):
        (ROOT/(name+'.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" font-family="DejaVu Sans, sans-serif"><defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 Z" fill="#64748b"/></marker></defs><rect width="{W}" height="{h}" rx="16" fill="#fff" stroke="#d5dce7" stroke-width="2"/>'+''.join(self.parts)+'</svg>')

def lanes(name,title,subtitle,rows,note):
    """Two independent paths, each with a header and 3 sequential states."""
    s=Svg(title,subtitle)
    y=132
    for label,boxes in rows:
        s.text(42,y+24,label,27,True,width=1110)
        for i,(v,c) in enumerate(boxes):
            x=42+i*385;s.cell(x,y+45,346,90,v,c,26)
            if i<2:s.arrow(x+351,y+90,x+380,y+90)
        y+=166
    h=s.note(y,note);s.save(name,h)

def snapshots(name,title,subtitle,cols,note):
    """Three or two snapshots. Each row has a semantic color and a state label."""
    s=Svg(title,subtitle); n=len(cols); gap=30; cw=(1116-gap*(n-1))/n
    max_rows=max(len(c[1]) for c in cols); y0=132
    for i,(label,rows) in enumerate(cols):
        x=42+i*(cw+gap);s.rect(x,y0,cw,82+max_rows*94,'gray')
        lines=wrap(label,cw-32,26,True)
        if len(lines)>2: raise ValueError(label)
        s.text(x+16,y0+31,label,26,True,cw-32)
        for j,(v,c) in enumerate(rows):
            s.cell(x+16,y0+82+j*94,cw-32,82,v,c,25)
    h=s.note(y0+82+max_rows*94+24,note);s.save(name,h)

lanes('01-flow','Как передать ошибку вызывающему коду?','Total() вызывает Lookup(), а main() вызывает Total().',[
('Код возврата: каждый уровень проверяет результат',[('Lookup() → -1','red'),('Total() → -1','amber'),('main(): обработка','green')]),
('Исключение: обработчик выбирается автоматически',[('Lookup(): throw','red'),('Total(): выход','amber'),('main(): catch','green')])], 'Исключение отделяет обычный результат от ошибки. Но выход из функций всё равно требует корректной очистки ресурсов.')
# hierarchy and catch order: clear separate rows
s=Svg('Как выбирается catch','range_error — публичный потомок runtime_error и exception.')
for i,t in enumerate(['std::exception','std::runtime_error','std::range_error']):
    s.cell(42,140+i*102,350,68,t,'blue',24)
    if i<2:s.arrow(217,212+i*102,217,238+i*102)
s.text(217,454,'иерархия типов',24,width=350,center=True)
for x,title,boxes in [(440,'Общий первым',[('catch(exception&) ✓','green'),('catch(range_error&)','gray')]),(820,'Частный первым',[('catch(range_error&) ✓','green'),('catch(exception&)','gray')])]:
    s.text(x,166,title,25,True,width=338)
    for j,(v,c) in enumerate(boxes):s.cell(x,193+j*100,338,80,v,c,23)
    s.text(x,412,'Поиск остановился на первом совпадении.',24,width=330)
h=s.note(490,'throw 7 не попадёт в catch(double): обычные арифметические преобразования при выборе catch не выполняются.');s.save('02-catch',h)
# unwind call frames
s=Svg('Stack unwinding: где вызываются деструкторы?','Пример: main() → Bar() → Foo(); исключение возникает в Foo().')
for i,(label,color) in enumerate([('Foo.second','red'),('Foo.first','amber'),('Bar','blue'),('main.inner','blue'),('main.outer','green')]):
    s.cell(55,140+i*66,365,58,label,color,24)
    if i<4:s.arrow(428,169+i*66,488,169+i*66)
for i,t in enumerate(['1. ~Foo.second()','2. ~Foo.first()','3. ~Bar()','4. ~main.inner()','5. main: catch; outer жив']):
    s.text(510,178+i*66,t,28,True,width=660)
h=s.note(497,'Полностью созданные локальные объекты покидаемых областей уничтожаются в обратном порядке. Код после throw не продолжается.');s.save('03-unwind',h)
snapshots('04-raw','Сырой указатель: память потеряна','Исключение возникает между new и delete.',[
('До throw',[('ptr = адрес X','blue'),('heap: int X = 42','green')]),('После выхода из Raw()',[('ptr уничтожен','gray'),('heap: int X жив','red')])], 'Уничтожение переменной-указателя не вызывает delete. Блок памяти потерян, если других владельцев нет.')
snapshots('05-raii','RAII: ресурс освобождается автоматически','Тот же сценарий, но память принадлежит unique_ptr.',[
('До throw',[('unique_ptr → X','blue'),('heap: int X = 42','green')]),('После выхода из Owned()',[('~unique_ptr()','amber'),('heap: X освобождён','green')])], 'Деструктор владельца выполняется при раскрутке стека. Именно владелец, а не catch, освобождает память.')
lanes('06-rethrow','Повторный throw: куда пойдёт ошибка?','Внутренний catch пишет сообщение, внешний решает, что делать.',[
('Внутренний try',[('throw runtime_error','red'),('catch(runtime_error&)','blue'),('throw;','red')]),
('Внешний try',[('тот же объект ошибки','amber'),('catch(exception&)','green'),('обработка завершена','green')])], 'Соседний catch(...) внутреннего try не получит повторно брошенное исключение.')
snapshots('07-slicing','Почему ловим исключение по ссылке','SpecialException наследуется от std::exception и переопределяет what().',[
('Объект исключения',[('SpecialException','purple'),('what(): SpecialException','green')]),('catch по значению',[('копия std::exception','amber'),('производная часть потеряна','red')]),('catch по ссылке',[('ссылка на оригинал','blue'),('what(): SpecialException','green')])], 'throw; повторно бросает оригинал даже из catch по значению. throw e создаёт новый объект по статическому типу e.')
lanes('08-noexcept','noexcept: граница распространения ошибки','noexcept не запрещает писать throw внутри функции.',[
('Обычная функция',[('Fail(): throw','red'),('Foo(): выход','amber'),('main(): catch','green')]),
('Функция Foo() noexcept',[('Fail(): throw','red'),('Foo(): граница','amber'),('std::terminate()','red')])], 'Внешний catch не спасёт. Исключение можно обработать внутри Foo, но оно не должно покинуть noexcept-функцию.')
snapshots('09-vector-move','vector: зачем move с noexcept','reserve(capacity()+1) требует новый буфер. Исходный буфер показан условно.',[
('До переноса',[('старый: A | B','blue'),('новый: пусто','gray')]),('Перенос A',[('старый: ? | B','amber'),('новый: A | пусто','green')]),('Перенос B',[('старый: ? | ?','gray'),('новый: A | B','green')])], 'Если перенос не бросает, переносим все элементы и освобождаем старый буфер. ? — допустимое moved-from состояние; точное значение неизвестно.')
snapshots('10-vector-copy','vector: почему копия помогает откату','Move может бросить, но копирование доступно. Вторая копия бросает.',[
('До копии',[('старый: A | B','blue'),('новый: пусто','gray')]),('Первая копия',[('старый: A | B','blue'),('новый: A | пусто','green')]),('Вторая копия бросила',[('старый: A | B','green'),('новый: уничтожен','red')])], 'Старые элементы не изменены. Уничтожаем созданные копии, освобождаем временный буфер, исходный vector сохраняет состояние.')
snapshots('11-constructor','Конструктор бросил: что уничтожается?','Pair содержит first, second (ThrowHolder) и third.',[
('Успели создать',[('Pair.first ✓','green'),('second.inside ✓','green'),('third: ещё нет','gray')]),('Тело second бросило',[('second: не завершён','red'),('third: не начат','gray'),('Pair: не завершён','red')]),('Раскрутка',[('~second.inside()','amber'),('~Pair.first()','amber'),('~Pair и ~second: нет','gray')])], 'Деструктор незавершённого целого объекта не вызывается, но его полностью созданные подобъекты очищаются.')
lanes('12-destructor','Деструктор не должен выпускать исключение','В демонстрации ~Holder() явно объявлен noexcept(false).',[
('Обычный выход из области',[('~Holder(): throw','red'),('раскрутка','amber'),('catch: cleanup failed','green')]),
('Уже распространяется ошибка',[('throw first failure','red'),('~Holder(): throw','red'),('std::terminate()','red')])], 'На практике: деструктор освобождает ресурс без выхода исключения. Если закрытие может не удаться, отдельный явный Close сообщает ошибку.')
snapshots('13-guarantees','Basic и strong: что осталось после ошибки?','Заказ до вызова: name=old, quantity=1. Новое количество — 2.',[
('До вызова',[('name = old','blue'),('quantity = 1','blue')]),('Basic: ошибка',[('name = old','green'),('quantity = 2','amber')]),('Strong: ошибка',[('name = old','green'),('quantity = 1','green')])], 'Basic: состояние допустимо, ресурсы не потеряны. Strong: состояние объекта осталось таким, как до вызова.')
snapshots('14-commit','Strong guarantee: подготовка и commit','Потенциально бросающие действия выполняются с временным объектом.',[
('1. Копируем',[('order: old, 1','blue'),('draft: old, 1','gray')]),('2. Готовим',[('order: old, 1','blue'),('draft: new, 2','amber')]),('3. Swap без throw',[('order: new, 2','green'),('draft: old, 1','gray')])], 'Если шаг 1 или 2 бросит, order не менялся. После успешного commit временный объект уничтожается.')
lanes('15-cost','Стоимость исключения: два разных пути','Бенчмарк выполняет одинаковые входы и проверяет одинаковые суммы.',[
('Успешная операция',[('вход корректен','blue'),('вычислить','blue'),('результат','green')]),
('Ошибка с throw',[('вход ошибочен','red'),('объект исключения','amber'),('поиск catch / cleanup','red')])], 'На распространённых ABI обычный путь часто не платит за активный поиск catch. Сам throw дороже; проверяем отдельно 0%, 1% и 100% ошибок.')
snapshots('16-values','Когда ошибка — часть обычного результата','Парсим число: ввод может быть некорректным по нормальному сценарию.',[
('Код возврата',[('int: 42 или -1','blue'),('нужно знать договор','amber')]),('optional<int>',[('42 или nullopt','blue'),('причина неизвестна','amber')]),('variant<int, Error>',[('42 или Error','blue'),('вид ошибки сохранён','green')])], 'В C++23 для пары «значение или ошибка» предусмотрен std::expected<T,E>. В проекте C++20 используем variant.')

# Более предметные схемы памяти вместо абстрактных карточек:
# локальный объект и динамическое хранилище разделены, стрелка означает адрес.
def memory_picture(owned):
    s=Svg('RAII: ресурс освобождается' if owned else 'Сырой указатель: ресурс потерян', 'До и после исключения: локальный объект и динамическая память.')
    for i,x in enumerate([42,618]):
        s.text(x,150,'До throw' if i==0 else 'После раскрутки',29,True,width=520)
        s.rect(x,176,540,125,'gray')
        s.text(x+18,207,'Локальная область функции',24,True,width=500)
        label=('unique_ptr: адрес X' if owned else 'int* ptr: адрес X') if i==0 else ('~unique_ptr() выполнен' if owned else 'ptr больше не существует')
        s.cell(x+28,222,484,60,label,'blue' if i==0 else 'gray',25)
        s.rect(x,363,540,128,'gray')
        s.text(x+18,394,'Динамическая память (heap)',24,True,width=500)
        s.cell(x+28,410,484,60,'X: int = 42' if i==0 or not owned else 'X: память освобождена','green' if i==0 or owned else 'red',25)
        if i==0:
            s.arrow(x+270,285,x+270,360)
            s.text(x+288,334,'адрес X',22,width=215)
        elif owned:
            s.arrow(x+270,285,x+270,360)
            s.text(x+288,335,'delete X',22,width=215)
        else:
            s.text(x+270,337,'нет владельца',24,True,width=490,center=True,color='#ae3e3e')
    h=s.note(515,'Деструктор владельца выполняется при раскрутке и вызывает удаление.' if owned else 'Сырой указатель не владеет ресурсом автоматически. catch не восстанавливает потерянный адрес.')
    s.save('05-raii' if owned else '04-raw',h)
memory_picture(False); memory_picture(True)

def vector_picture(name,title,subtitle,states,note):
    s=Svg(title,subtitle)
    for i,(label,old,new,oldcolor,newcolor) in enumerate(states):
        x=42+i*385
        s.rect(x,132,346,322,'gray')
        s.text(x+16,164,label,26,True,width=314)
        for yy,caption,vals,colors in [(214,'Старый буфер',old,oldcolor),(332,'Новый буфер',new,newcolor)]:
            s.text(x+20,yy-11,caption,23,True,width=306)
            for j,(v,c) in enumerate(zip(vals,colors)):
                s.cell(x+20+j*156,yy,150,78,v,c,27)
        if i<2: s.arrow(x+350,300,x+378,300)
    h=s.note(478,note);s.save(name,h)
vector_picture('09-vector-move','vector: небросающий перенос','Условно два элемента A, B; «?» — допустимое moved-from состояние.',[
('1. До переноса',['A','B'],['—','—'],['blue','blue'],['gray','gray']),
('2. Move A',['?','B'],['A','—'],['amber','blue'],['green','gray']),
('3. Move B',['?','?'],['A','B'],['amber','amber'],['green','green'])], 'После успешного переноса всех элементов старый буфер уничтожается. Move с noexcept исключает отказ из конструктора переноса.')
vector_picture('10-vector-copy','vector: копирование и откат','Копируем A, затем при построении копии B возникает исключение.',[
('1. До копирования',['A','B'],['—','—'],['blue','blue'],['gray','gray']),
('2. Copy A',['A','B'],['A','—'],['blue','blue'],['green','gray']),
('3. Copy B бросил',['A','B'],['очищен','очищен'],['green','green'],['gray','gray'])], 'Новый буфер освобождён, старые A и B не были изменены. Это позволяет сохранить исходное состояние.')
vector_picture('17-vector-risk','Почему бросающий move усложняет откат','Мысленный сценарий: move A изменил источник, затем move B бросил.',[
('1. Начало',['A','B'],['—','—'],['blue','blue'],['gray','gray']),
('2. Move A',['?','B'],['A','—'],['amber','blue'],['green','gray']),
('3. Move B бросил',['?','?'],['A','—'],['red','amber'],['green','gray'])], 'Нельзя просто уничтожить временный буфер и вернуть прежние A, B: восстановление тоже может бросить. Схема иллюстрирует риск, а не гарантированное состояние vector.')
