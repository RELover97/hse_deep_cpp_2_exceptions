#!/usr/bin/env python3
"""Визуальный конспект. Генерирует SVG и Markdown. Pillow + Pygments.
Все размеры измеряются до записи SVG; не требует браузера для генерации.
"""
from pathlib import Path
from html import escape
from PIL import ImageFont
from pygments import lex
from pygments.lexers import CppLexer
from pygments.token import Comment, Keyword, String, Number, Name, Operator
import re
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'images'/'seminar'; OUT.mkdir(parents=True,exist_ok=True)
W,H=1600,900
BG='#F7F9FC'; INK='#1B293C'; MUT='#596B80'; LINE='#DCE4ED'; ACC='#315C86'; CODE='#23354B'; WHITE='#FFFFFF'
PALETTE={'blue':('#EAF1F8','#315C86'),'green':('#E8F3EF','#246951'),'amber':('#FBF1DF','#865B25'),'red':('#F9E8E7','#9D4547'),'gray':('#EDF1F6','#596B80'),'purple':('#EAF1F8','#315C86')}
FONTDIR=Path('/usr/share/fonts/truetype/dejavu')
F={'body':('DejaVu Sans','DejaVuSans.ttf',400,'normal'),'title':('DejaVu Sans','DejaVuSans-Bold.ttf',700,'normal'),'mono':('DejaVu Sans Mono','DejaVuSansMono.ttf',400,'normal'),'comment':('DejaVu Sans Mono','DejaVuSansMono-Oblique.ttf',400,'italic')}
from functools import lru_cache
@lru_cache(None)
def font(style,size): return ImageFont.truetype(str(FONTDIR/F[style][1]),size)
def measure(t,style,size): return font(style,size).getlength(t)
def wrap(t,w,style,size):
    out=[]
    for paragraph in t.split('\n'):
        line=''
        for word in paragraph.split():
            cand=(line+' '+word).strip()
            if line and measure(cand,style,size)>w:
                out.append(line);line=word
            else: line=cand
        out.append(line)
    if any(measure(t,style,size)>w+1 for t in out): raise ValueError(f'width {w}: {out}')
    return out
slides=[]
class Slide:
    def __init__(self,section,title,next_,tag='РАЗБОР'):
        self.n=len(slides)+1; self.section=section; self.title=title; self.next=next_; self.tag=tag; self.p=[];self.code_blocks=[]
        self.rect(0,0,W,H,BG,r=0);self.rect(0,0,W,8,ACC,r=0)
        self.rect(64,23,1472,39,WHITE,LINE,r=8)
        self.text(82,49,section.upper(),21,'title',ACC)
        self.text(1195,49,tag,20,'title',MUT,anchor='end')
        self.text(1518,49,f'СЛАЙД {self.n:02d}',20,'title',ACC,anchor='end')
        size=43
        while measure(title,'title',size)>1470: size-=1
        if size<36: raise ValueError(title)
        self.text(64,113,title,size,'title')
        self.rect(64,135,1472,1,LINE,r=0)
        self.rect(64,810,1472,62,WHITE,LINE,10)
        self.rect(64,810,6,62,ACC,r=3)
        self.text(86,849,'ДАЛЕЕ',21,'title',ACC)
        lines=wrap(next_,1310,'body',25)
        if len(lines)>2: raise ValueError(f'footer too long: {next_}')
        for i,line in enumerate(lines): self.text(200,850 if len(lines)==1 else 836+i*29,line,25,'body',INK,maxw=1310)
        slides.append(self)
    def rect(self,x,y,w,h,fill,stroke=None,r=16):
        assert x>=0 and y>=0 and x+w<=W+.01 and y+h<=H+.01,(self.n,x,y,w,h)
        self.p.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"'+(f' stroke="{stroke}" stroke-width="2"' if stroke else '')+'/>')
    def text(self,x,y,t,size=32,style='body',color=INK,anchor='start',maxw=None):
        if maxw is not None and measure(t,style,size)>maxw+1: raise ValueError(f'{self.n} text too wide {t!r} {measure(t,style,size)} > {maxw}')
        fam,_,weight,italic=F[style]; self.p.append(f'<text x="{x}" y="{y}" font-family="{fam}, sans-serif" font-size="{size}" font-weight="{weight}" font-style="{italic}" fill="{color}" text-anchor="{anchor}" xml:space="preserve">{escape(t)}</text>')
    def para(self,x,y,t,w,size=32,style='body',color=INK,maxh=1000):
        lines=wrap(t,w,style,size); step=size*1.35
        if len(lines)*step>maxh+1: raise ValueError(f'{self.n} height: {t} ({len(lines)} lines)')
        for i,l in enumerate(lines): self.text(x,y+i*step,l,size,style,color,maxw=w)
        return len(lines)*step
    def arrow(self,x,y,x2,y2,color=ACC,dash=False):
        self.p.append(f'<path d="M{x} {y} L{x2} {y2}" fill="none" stroke="{color}" stroke-width="4" stroke-linecap="round" marker-end="url(#arrow)"'+(' stroke-dasharray="8 7"' if dash else '')+'/>')
    def box(self,x,y,w,h,label,body='',kind='blue',mono=None):
        fill,edge=PALETTE[kind]; self.rect(x,y,w,h,WHITE,LINE,r=12);self.rect(x,y,6,h,edge,r=3)
        lh=self.para(x+25,y+42,label,w-50,29,'title',edge,maxh=80)
        yy=y+42+lh+12
        if mono:
            self.rect(x+22,yy-28,w-44,58,fill,r=10)
            fs=29
            while measure(mono,'mono',fs)>w-76 and fs>19: fs-=1
            self.text(x+38,yy+11,mono,fs,'mono',INK,maxw=w-76); yy+=70
        if body:
            fs=36 if h>=390 else 32
            while len(wrap(body,w-50,'body',fs))*fs*1.35>h-(yy-y)+20 and fs>25: fs-=1
            self.para(x+25,yy,body,w-50,fs,'body',INK,maxh=h-(yy-y)+20)
    def note(self,t,kind='blue',y=700):
        fill,edge=PALETTE[kind];self.rect(64,y,1472,86,fill,r=14);self.rect(64,y,7,86,edge,r=3)
        self.para(88,y+33,t,1420,28,'body',INK,maxh=77)
    def code(self,x,y,w,h,src,label='C++ · фрагмент',size=28):
        self.rect(x,y,w,h,CODE,r=12); self.text(x+22,y+35,label,22,'title','#C0D2E4',maxw=w-44)
        self.rect(x+20,y+48,w-40,1,'#53677F',r=0)
        lines=src.strip('\n').splitlines(); step=size*1.32
        while (78+(len(lines)-1)*step+size*.25>h-8 or any(measure(l,'mono',size)>w-52 for l in lines)) and size>20:
            size-=1; step=size*1.32
        if 78+(len(lines)-1)*step+size*.25>h-8: raise ValueError(f'{self.n} code height {len(lines)} {h}')
        for i,line in enumerate(lines):
            if measure(line,'mono',size)>w-52: raise ValueError(f'{self.n} code width {line}')
            # Lex per line: source has no multiline string or block comments.
            xx=x+25;yy=y+78+i*step
            for tok,val in lex(line,CppLexer()):
                val=val.rstrip('\n')
                if not val: continue
                color='#E9F0F7';style='mono'
                if tok in Comment: color='#BCD6C3';style='comment'
                elif tok in Keyword: color='#D7C2FF'
                elif tok in String: color='#F4D59B'
                elif tok in Number: color='#A8D9F0'
                elif tok in Name.Function: color='#A8D9F0'
                self.text(xx,yy,val,size,style,color);xx+=measure(val,'mono',size)
        self.code_blocks.append((label,src.strip('\n')))
    def task(self,have,want,question,mono1=None,mono2=None):
        self.box(64,190,686,420,'ИСХОДНАЯ СИТУАЦИЯ',have,'blue',mono1)
        self.arrow(765,400,833,400)
        self.box(850,190,686,420,'ТРЕБОВАНИЕ',want,'green',mono2)
        self.note(question,'amber')
    def flow(self,items,y=220,h=260,arrows=True):
        n=len(items);gap=48;ww=(1472-gap*(n-1))/n
        for i,item in enumerate(items):
            label,body,kind,*rest=item; mono=rest[0] if rest else None
            xx=64+i*(ww+gap);self.box(xx,y,ww,h,label,body,kind,mono)
            if arrows and i<n-1:self.arrow(xx+ww+6,y+h/2,xx+ww+gap-6,y+h/2)
    def save(self):
        path=OUT/f'{self.n:02d}.svg'; path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><title>{escape(self.title)}</title><defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 Z" fill="{ACC}"/></marker></defs>'+''.join(self.p)+'</svg>')

def task(sec,title,have,want,q,nxt,mono1=None,mono2=None):
    s=Slide(sec,title,nxt,'ЗАДАЧА');s.task(have,want,q,mono1,mono2);return s

def codepair(sec,title,src,notes,nxt,label='C++ · фрагмент',size=28):
    s=Slide(sec,title,nxt,'КОД');s.code(64,180,930,590,src,label,size)
    # compact side panel: one or two points
    y=180
    for i,(head,body,kind) in enumerate(notes):
        hh=240 if len(notes)==2 else 365
        s.box(1020,y,516,hh,head,body,kind);y+=hh+18
    return s

A='01 · Передача ошибки'; B='02 · Раскрутка и RAII'; C='03 · noexcept'; D='04 · Безопасность'; E='05 · Стоимость'; FSEC='06 · Тип результата'
# Одна задача; сначала данные и требуемый результат, затем декомпозиция,
# обычный return, код ошибки и причина введения throw.
s=Slide(A,'Задача: рассчитать стоимость покупки','Разобьём эту задачу на поиск цены, расчёт суммы и вывод ответа.','ЗАДАЧА')
s.para(64,213,'Пишем программу для магазина. Покупатель указывает номер товара и хочет купить две единицы. В каталоге хранится цена одной единицы. Программа должна вывести стоимость покупки или сообщить, что товара нет.',1472,35,'body',INK,maxh=155)
s.rect(64,365,1472,76,WHITE,LINE);s.text(88,413,'Каталог:',29,'title',ACC);s.text(310,413,'товар №42 — 100 ₽ за единицу; других товаров нет',33,'body')
for i,(heading,line1,line2,c) in enumerate([('Пример 1 · товар существует','Ввод: №42','Ответ: 100 × 2 = 200 ₽','green'),('Пример 2 · товара нет','Ввод: №0','Ответ: «Товар не найден»','red')]):
    x=64+i*756;s.rect(x,465,716,209,WHITE,LINE);s.rect(x,465,7,209,PALETTE[c][1],r=3)
    s.text(x+26,508,heading,30,'title',PALETTE[c][1],maxw=666);s.text(x+26,562,line1,32,'body');s.text(x+26,626,line2,35,'body',INK,maxw=666)
s.note('Демонстрационная программа проверит оба номера, 42 и 0, без ввода с клавиатуры. Вывод — в консоль.','blue')
s=Slide(A,'Как организуем решение в программе?','Сначала решим простой случай: товар найден, достаточно обычного return.')
s.para(64,205,'Разделим задачу на три части: поиск цены, расчёт суммы и вывод ответа. Для каждой части напишем функцию.',1472,30,'body',INK,maxh=100)
# Горизонтальные стрелки обозначают вызов; обратные — возвращаемое значение.
for i,(title,fn,body) in enumerate([('Точка входа','main()','Берёт номер товара, вызывает расчёт, выводит ответ.'),('Расчёт покупки','TotalCode(id)','Вызывает поиск, умножает цену на 2.'),('Поиск в каталоге','LookupCode(id)','Ищет цену одной единицы по номеру.')]):
    s.box(64+i*507,306,458,318,title,body,'blue',fn)
    if i<2:s.arrow(64+i*507+464,455,64+i*507+500,455)
s.text(800,288,'Вызовы слева направо · id — номер товара',26,'title',ACC,anchor='middle')
s.arrow(1309,648,800,648);s.arrow(800,648,291,648)
s.text(1055,683,'цена одной единицы',27,'body',MUT,anchor='middle');s.text(545,683,'итоговая стоимость',27,'body',MUT,anchor='middle')
s.note('TotalCode и LookupCode — наши имена функций. Сначала используем обычный return; смысл Code станет понятен при отказе.','blue')
s=Slide(A,'Знакомый инструмент: обычный return','А что вернуть из LookupCode, когда цены нет?','УСПЕШНЫЙ СЛУЧАЙ')
s.para(64,204,'Товар №42 есть в каталоге. В этой ситуации знакомых вызовов функций и return вполне достаточно.',1472,32,'body',INK,maxh=100)
s.flow([('Поиск цены','LookupCode(42) возвращает цену.','blue','return 100;'),('Расчёт суммы','TotalCode(42) получает цену и умножает на 2.','blue','return 100 * 2;'),('Вывод результата','main получает итог и выводит его.','green','200 ₽')],y=292,h=340)
s.note('Тип результата обеих функций — int. Число 100 означает цену, 200 — стоимость покупки.','blue')
s=Slide(A,'Как сообщить, что товар отсутствует?','Теперь каждая функция должна соблюдать соглашение о значении −1.','НОВОЕ ТРЕБОВАНИЕ')
s.box(64,180,716,390,'Прежний return','LookupCode должен вернуть int. Для товара №0 цены нет. Нельзя вернуть обычную цену — её не существует.','amber','LookupCode(0)')
s.box(820,180,716,390,'Код ошибки','Все цены в нашей задаче неотрицательны. Договоримся: −1 означает «товар не найден», а не цену.','blue','return -1;')
s.note('Это соглашение внутри нашей программы, а не особое поведение return или встроенный код ошибки C++.','gray')
s=codepair(A,'Код возврата: передаём ошибку выше','''int LookupCode(int id) {
    if (id != 42) {
        return -1; // цены нет
    }
    return 100;
}

int TotalCode(int id) {
    int price = LookupCode(id);
    if (price == -1) {
        return -1; // передать ошибку
    }
    return price * 2;
}''',[('Поиск','Если id = 0, LookupCode возвращает −1 вместо цены.','amber'),('Расчёт','TotalCode проверяет результат до умножения. Если цены нет, возвращает −1 дальше.','blue')],'Осталось проверить итог в main и вывести правильный ответ.',size=27)
s=Slide(A,'main получает сумму или код ошибки','Решение работает. Но что произойдёт, если забыть одну из проверок?','КОД')
s.code(64,180,840,580,'''// Фрагмент main, номер товара — id.
const int result = TotalCode(id);
if (result == -1) {
    // Не выводим ошибку как цену.
    std::cout << "code: error\\n";
} else {
    std::cout << "code: " << result << '\\n';
}''','examples/01-error-flow.cpp',30)
s.box(936,180,600,242,'Товар №42','LookupCode → 100. TotalCode → 200. main выводит code: 200.','green')
s.box(936,440,600,320,'Товар №0','LookupCode → −1. TotalCode → −1. main проверяет код и выводит code: error.','amber')
s=Slide(A,'Одна забытая проверка превращает ошибку в цену','Нужно отделить передачу ошибки от обычного результата. Определим, что такое исключение.','ОГРАНИЧЕНИЕ')
s.code(64,180,1472,240,'''int TotalWithoutCheck(int id) {
    // Ошибка: не проверили результат LookupCode.
    return LookupCode(id) * 2;
}''','Намеренно неправильный вариант · для сравнения',32)
s.flow([('Товар №0','LookupCode сообщает об отсутствии цены.','amber','-1'),('Расчёт','Забыли проверить код, выполняется умножение.','red','-1 * 2 = -2'),('Вывод','−2 не равен коду ошибки −1. Поэтому итог принят за сумму.','red','without check: -2')],y=451,h=330)
# Сначала определяем понятия, затем показываем синтаксис и реальные типы.
s=Slide(A,'Исключение — отдельный способ передать ошибку','Нужен тип объекта ошибки. Стандартная библиотека уже предоставляет подходящие классы.','ПОНЯТИЕ')
s.box(64,190,716,245,'Обычный return','Передаёт значение в вызывающую функцию. Код ошибки приходится проверять вручную.','blue','return -1;')
s.box(820,190,716,245,'Исключение','Прерывает обычный ход вычисления. Передаёт объект ошибки подходящему обработчику.','green')
s.rect(64,463,1472,212,WHITE,LINE,r=12)
s.text(88,507,'Что представляет собой объект ошибки?',30,'title',ACC)
for x,w,head,body,c in [(88,700,'Тип','Какой вид ошибки?','blue'),(808,704,'Значение / данные','Что именно произошло?','blue')]:
    s.rect(x,531,w,119,PALETTE[c][0],r=10);s.text(x+20,572,head,29,'title',PALETTE[c][1]);s.text(x+20,620,body,27,'body',INK,maxw=w-40)
s.note('Объект может быть даже int. Обычно выбирают класс: он задаёт тип ошибки, может хранить данные и предоставлять методы.','blue')
s=Slide(A,'Какие классы исключений уже есть в C++?','Для отсутствующего товара выберем runtime_error: он хранит текст, который можно получить через what().','ПОНЯТИЕ')
s.rect(540,182,520,72,PALETTE['blue'][0],LINE);s.text(800,229,'std::exception',33,'mono',anchor='middle')
for x,t,desc in [(64,'std::logic_error','Нарушение условий'),(572,'std::runtime_error','Ошибка при выполнении'),(1080,'std::bad_alloc','Ошибка выделения памяти')]:
    s.arrow(800,256,x+228,310);s.rect(x,318,456,104,WHITE,LINE,r=12);s.text(x+228,357,t,29,'mono',anchor='middle');s.text(x+228,397,desc,25,'body',MUT,anchor='middle')
for x,items in [(64,['std::invalid_argument','std::out_of_range']),(572,['std::range_error','std::overflow_error'])]:
    for i,t in enumerate(items):
        yy=466+i*77; s.p.append(f'<path d="M{x+28} 424 V{yy+29}" fill="none" stroke="{ACC}" stroke-width="3"/>');s.arrow(x+28,yy+29,x+61,yy+29);s.rect(x+66,yy,390,58,PALETTE['blue'][0],LINE,r=10);s.text(x+261,yy+38,t,26,'mono',anchor='middle')
s.note('Часть дерева наследования: стрелка от базы к наследнику. std::exception задаёт виртуальный метод what() для диагностического сообщения.','blue')
s=codepair(A,'Создаём объект ошибки из готового класса','''#include <iostream>
#include <stdexcept>

int main() {
    // Создаём обычный объект класса.
    std::runtime_error error("product not found");

    // what() возвращает сообщение объекта.
    std::cout << error.what() << '\\n';
}''',[('Класс и объект','runtime_error — тип. error — конкретный объект с сообщением.','blue'),('Пока нет броска','Будет выведен product not found. Само создание объекта не прерывает выполнение.','green')],'Объект уже есть. Как прервать вычисление и передать его обработчику?',label='examples/02-standard-exception.cpp',size=28)
s=Slide(A,'Три конструкции: throw, try и catch','Применим эти конструкции к нашим функциям поиска цены и расчёта стоимости.','ПОНЯТИЕ')
s.flow([('try','Блок кода, для которого задаём обработчики ошибок.','blue','try'),('throw','Создаёт объект исключения и начинает поиск обработчика.','red','throw error;'),('catch','Обработчик подходящего типа. const T& e — ссылка на объект без копии.','green','catch (const T& e)')],h=390,arrows=False)
s.note('T — тип объекта или его однозначный публичный базовый класс. Нет подходящего catch — std::terminate (обычно аварийное завершение).','blue')
s=codepair(A,'Исключение передаёт ошибку до обработчика','''int Lookup(int id) {
    if (id != 42) {
        throw std::runtime_error("product not found");
    }
    return 100;
}

int Total(int id) {
    return Lookup(id) * 2;
}''',[('Объект ошибки','throw передаёт объект с текстом ошибки. Умножения не будет.','red'),('Total и Lookup','Те же роли, имена без Code. Total не проверяет −1: исключение само прерывает вычисление.','blue')],'Теперь используем уже знакомый catch в main: получим сообщение об ошибке.',size=25)
s=codepair(A,'try и catch: граница обработки ошибки','''// Внутри main, id — номер товара.
try {
    const int total = Total(id);
    std::cout << total << '\\n';
} catch (const std::runtime_error& e) {
    // Здесь формируем ответ об ошибке.
    std::cout << e.what() << '\\n';
}''',[('id = 42','Lookup → 100, Total → 200. Обработчик не выполняется.','green'),('id = 0','Lookup бросает. Total покидается. Выполняется catch в main.','red')],'Сравним движение ошибки через три функции.')
s=Slide(A,'Ошибка проходит через те же три уровня','runtime_error хранит текст. Если хотим получить номер товара как число, нужен собственный класс с полем id.')
for j,(heading,labels,notes,colors) in enumerate([
('Код возврата',['LookupCode(id)','TotalCode(id)','main()'],['return -1','проверить и вернуть -1','проверить и сообщить'],['red','amber','green']),
('Исключение',['Lookup(id)','Total(id)','main()'],['throw','покинуть функцию','подходящий catch'],['red','amber','green'])]):
    yy=180+j*272;s.text(64,yy+32,heading,31,'title',INK)
    for i,(l,n,c) in enumerate(zip(labels,notes,colors)):
        x=64+i*507;s.rect(x,yy+58,458,142,WHITE,LINE);s.rect(x,yy+58,7,142,PALETTE[c][1],r=3)
        s.text(x+22,yy+106,l,30,'mono',INK);s.para(x+22,yy+157,n,420,28,'body',PALETTE[c][1],maxh=70)
        if i<2:s.arrow(x+465,yy+129,x+499,yy+129)
s.note('Сверху ошибки возвращаются вручную. Снизу средняя функция не проверяет код, а управление передаётся обработчику.','blue')
s=codepair(A,'Свой тип ошибки хранит номер товара','''class ProductNotFound : public std::runtime_error {
public:
    explicit ProductNotFound(int id)
        : std::runtime_error("product not found"),
          id_(id) {
    }

    int Id() const {
        return id_; // данные ошибки
    }

private:
    int id_;
};''',[('Зачем наследование?','Получаем общий виртуальный интерфейс what() для разных ошибок.','blue'),('Зачем свой класс?','Специальный обработчик может узнать номер отсутствующего товара.','green')],'Посмотрим, как бросить и обработать этот объект.',size=24)
s=codepair(A,'Обработчик получает объект с данными','''int Lookup(int id) {
    if (id != 42) {
        throw ProductNotFound(id);
    }
    return 100;
}

// В main:
try {
    Lookup(0);
} catch (const ProductNotFound& e) {
    std::cout << e.what() << "; id=" << e.Id();
}''',[('Что передали?','Объект ProductNotFound с сообщением и id = 0.','blue'),('Что получим?','product not found; id=0. Через std::exception доступен общий what().','green')],'Общий catch умеет вывести любую такую ошибку. А если для одного вида нужна особая реакция?',size=26)
s=Slide(A,'Выбрать нужный обработчик','Оба catch подходят к range_error. Проверим, влияет ли порядок их записи.','ЗАДАЧА')
s.para(64,215,'Продолжаем пример магазина: рассчитываем скидку в процентах. Допустимо от 0 до 100 %. Если получаем 120 %, хотим сообщить об ошибке скидки, а при другом сбое — вывести обычное сообщение.',1472,32,'body',INK,maxh=130)
s.box(64,332,716,245,'Скидка = 120 %','Вывести сообщение: «Скидка вне допустимого диапазона».','amber','std::range_error')
s.box(820,332,716,245,'Другая ошибка','Например, данные недоступны. Вывести обычное сообщение об ошибке.','blue','std::runtime_error')
s.rect(64,598,1472,84,WHITE,LINE,r=12)
s.text(88,630,'Вспомним наследование:',25,'title',ACC)
s.text(88,663,'range_error  →  runtime_error  →  exception',29,'mono',INK)
s.text(1100,650,'к базовым классам',25,'body',MUT)
s.note('Нужны два catch: для range_error и для std::exception. В демонстрации сразу бросаем ошибку: specific first — специальная реакция, general first — общая.','blue')
s=Slide(A,'Выбирается первый подходящий catch','Ошибка дошла до обработчика — что стало с локальными объектами?','КОД')
s.code(64,180,716,454,'''try {
    throw std::range_error("bad range");
} catch (const std::exception& e) {
    // Общий обработчик уже подходит.
    std::cout << "general first: "
              << e.what() << '\\n';
} catch (const std::range_error&) {
    // Недостижим: первый catch победил.
    std::cout << "not reached\\n";
}''','Неудачный порядок',25)
s.code(820,180,716,454,'''try {
    throw std::range_error("bad range");
} catch (const std::range_error& e) {
    // Сначала специальная реакция.
    std::cout << "specific first: "
              << e.what() << '\\n';
} catch (const std::exception&) {
    // Общий запасной обработчик.
    std::cout << "general\\n";
}''','Сначала конкретный тип',25)
s.text(88,668,'Вывод: general first: bad range',26,'mono',PALETTE['red'][1],maxw=666)
s.text(844,668,'Вывод: specific first: bad range',26,'mono',PALETTE['green'][1],maxw=666)
s.note('catch(...) ставим последним. Обычные числовые преобразования не выполняются: throw 7 не подходит к catch(double).','amber')
# unwind
s=task(B,'Увидеть, как исключение покидает функции','Мы умеем передавать ошибку через вызовы: main вызывает Bar (посредник), Bar вызывает Foo (источник ошибки). Создадим в них локальные объекты.','Бросить исключение в Foo и поймать его в main. Увидеть, какие объекты уничтожаются.','Раскрутка стека — выход из областей до подходящего обработчика с уничтожением полностью созданных локальных объектов.','Создадим Holder с печатью в конструкторе и деструкторе; uncaught_exceptions() покажет, распространяется ли исключение.')
s=codepair(B,'Holder делает время жизни видимым','''struct Holder {
    std::string_view name;

    explicit Holder(std::string_view n) : name(n) {
        std::cout << "+ " << name << '\\n';
    }

    ~Holder() {
        const bool unwinding =
            std::uncaught_exceptions() > 0;
        std::cout << "- " << name
            << (unwinding ? " [unwinding]"
                          : " [normal]") << '\\n';
    }
};''',[('Конструктор','Пишет имя при создании каждого экземпляра.','green'),('Деструктор','Пишет имя. uncaught_exceptions() — число ещё не пойманных исключений в потоке.','amber')],'Создадим Holder в трёх вложенных функциях.',size=25)
s=Slide(B,'Какие функции вызываются?','Кадр стека — состояние активного вызова функции. На следующем слайде увидим кадры main, Bar и Foo в момент throw.','КОД')
s.code(64,180,716,584,'''void Foo() {
    Holder first{"Foo.first"};
    Holder second{"Foo.second"};
    // Исключение вместо return.
    throw std::runtime_error("failure");
}

void Bar() {
    Holder bar{"Bar"};
    Foo();
    // Эта строка не выполнится.
    Holder never{"never"};
}''','Foo — источник, Bar — посредник',24)
s.code(820,180,716,584,'''int main() {
    // Вне try: живёт до конца main.
    Holder outer{"main.outer"};

    try {
        Holder inner{"main.inner"};
        Bar();
    } catch (const std::exception& e) {
        std::cout << "caught: "
                  << e.what() << '\\n';
    }
    std::cout << "continue main\\n";
}''','main — обработчик',24)
# four stable snapshots
for idx,(title,states,annotation,nxt) in enumerate([
('1. В момент throw все пять объектов живы',[['second','first'],['bar'],['inner','outer']],'Foo не возвращает управление обычным способом. Подходящий обработчик находится в main.','Покидаем Foo: уничтожаем second, затем first.'),
('2. Функция Foo покинута',[[],['bar'],['inner','outer']],'Деструкторы second и first уже вызваны. В Bar строка после Foo() не выполняется.','Покидаем Bar: уничтожаем bar.'),
('3. Функция Bar покинута',[[],[],['inner','outer']],'Объект never не создавался. Осталось покинуть блок try внутри main.','Уничтожаем inner и входим в catch.'),
('4. В main начался обработчик',[[],[],['outer']],'outer создан вне try: он жив до обычного выхода из main.','Проверим последовательность по выводу программы.')]):
    s=Slide(B,title,nxt,'СТЕК ВЫЗОВОВ')
    for j,(fn,role,vals) in enumerate(zip(['Foo()','Bar()','main()'],['Источник исключения','Вызывающая функция','Внешний обработчик'],states)):
        y=190+j*155;s.rect(64,y,1472,134,WHITE if vals else '#EDF1F6',LINE)
        s.text(92,y+44,fn,34,'mono',INK if vals else MUT);s.text(92,y+84,role,25,'body',MUT)
        if vals:
            for k,v in enumerate(vals):
                xx=635+k*420;s.rect(xx,y+24,385,84,PALETTE['green'][0],r=10);s.text(xx+192,y+76,v,32,'mono',PALETTE['green'][1],anchor='middle')
        else:s.text(635,y+79,'Кадр покинут · локальные объекты уничтожены',29,'body',MUT)
    s.note(annotation,'blue')
s=Slide(B,'Запуск подтверждает порядок деструкторов','Посмотрим на стек вызовов в GDB.','ДЕМОНСТРАЦИЯ')
s.code(64,180,716,600,'''+ main.outer
+ main.inner
+ Bar
+ Foo.first
+ Foo.second
- Foo.second [unwinding]
- Foo.first [unwinding]
- Bar [unwinding]
- main.inner [unwinding]
caught: failure
continue main
- main.outer [normal]''','Фактический вывод',28)
s.box(820,180,716,255,'Раскрутка стека','Полностью созданные локальные объекты уничтожены в обратном порядке при выходе из областей.','amber')
s.box(820,454,716,286,'После catch','main продолжает работу. outer уничтожается при обычном выходе. При непойманном исключении раскрутка не гарантирована.','green')
s=Slide(B,'GDB: наблюдаем кадры и деструкторы','Теперь применим раскрутку к реальному ресурсу.','ДЕМОНСТРАЦИЯ')
s.code(64,180,716,580,'''(gdb) catch throw
(gdb) catch catch
(gdb) break 'Holder::~Holder()'

# После старта под отладчиком:
(gdb) bt

# На каждой следующей остановке:
(gdb) continue
(gdb) bt
# Только внутри деструктора:
(gdb) print this->name''','Debug-сборка · команды наблюдения GDB',26)
s.box(820,180,716,255,'На throw','В bt ожидаются Foo, Bar, main и кадры runtime.','blue')
s.box(820,454,716,286,'На деструкторе / catch','Сравниваем bt и имя объекта. К входу в catch кадры Foo и Bar исчезли.','green')
# RAII
s=task(B,'Не потерять память при исключении','Функция выделяет int через new, затем выполняет операцию, которая может бросить.','Освободить память и при обычном выходе, и при исключении.','Достаточно ли перехватить исключение снаружи?','Сравним ручное владение и автоматическое освобождение ресурса деструктором владельца.')
s=Slide(B,'Сырой указатель не освобождает память','Заменим указатель на объект-владелец: RAII связывает ресурс со временем жизни объекта.','КОД')
s.code(64,180,850,565,'''void Raw(bool fail) {
    int* ptr = new int{42};
    std::cout << "raw value=" << *ptr << '\\n';
    if (fail) {
        throw std::runtime_error(
            "failure before delete");
    }
    delete ptr; // пропущено при throw
}''','examples/06-new-and-unwinding.cpp',27)
def memory_states(s,owned):
    for i in range(2):
        y=180+i*296;s.rect(950,y,586,278,WHITE,LINE)
        s.text(974,y+37,'До throw' if i==0 else 'После раскрутки',28,'title',ACC)
        s.text(974,y+78,'Локальная область',23,'body',MUT)
        s.text(1273,y+78,'Динамическая память',22,'body',MUT)
        local=('unique_ptr' if owned else 'int* ptr') if i==0 else ('~unique_ptr()' if owned else 'ptr исчез')
        dest='int = 42' if i==0 or not owned else 'освобождена'
        s.rect(974,y+96,248,86,PALETTE['blue' if i==0 else 'gray'][0],r=10)
        s.text(1098,y+149,local,27,'mono',anchor='middle')
        c='blue' if i==0 else ('green' if owned else 'red')
        s.rect(1273,y+96,239,86,PALETTE[c][0],r=10);s.text(1392,y+149,dest,24,'mono',PALETTE[c][1],anchor='middle')
        if i==0:s.arrow(1227,y+139,1268,y+139)
        elif owned:s.arrow(1227,y+139,1268,y+139,color=PALETTE['green'][1])
        s.para(974,y+220,('Владелец хранит адрес X.' if owned else 'Указатель хранит адрес X.') if i==0 else ('Деструктор освободил ресурс.' if owned else 'Память осталась без владельца.'),538,26,'body',INK,maxh=70)
memory_states(s,False)
s=Slide(B,'RAII: ресурс принадлежит объекту','RAII — Resource Acquisition Is Initialization: ресурс освобождается деструктором владельца. А если catch не подходит?','КОД')
s.code(64,180,850,565,'''void Owned(bool fail) {
    auto ptr = std::make_unique<int>(42);
    std::cout << "owned value=" << *ptr << '\\n';
    if (fail) {
        throw std::runtime_error(
            "failure with RAII");
    }
    // ~unique_ptr() освободит память.
}''','Та же задача · другой владелец',27)
memory_states(s,True)
s=task(B,'Обработчик не подходит по типу','В предыдущем примере RAII освободил память. Теперь MakeHolder создаёт владельца, Wrapper ловит не тот тип ошибки.','Передать ошибку в main и освободить ресурс, даже если Wrapper не умеет обработать ошибку.','Очистка связана с выходом из области, а не с наличием catch в каждой функции.','Посмотрим, кто владеет ресурсом, затем проследим исключение.')
s=codepair(B,'Владелец IntHolder содержит unique_ptr',
'''class IntHolder {
public:
    explicit IntHolder(int value)
        : ptr_(std::make_unique<int>(value)) {
    }

    ~IntHolder() {
        std::cout << "~IntHolder\\n";
    }

private:
    std::unique_ptr<int> ptr_;
};''',[('RAII-поле','ptr_ владеет int. После тела деструктора IntHolder будет уничтожено и поле ptr_.','green'),('Следствие','Не нужно писать delete в catch. Владение не зависит от того, кто поймает ошибку.','blue')],'Что произойдёт, если Wrapper ловит не тот тип?',size=25)
s=codepair(B,'RAII работает без подходящего catch','''void MakeHolder() {
    IntHolder holder{42};
    throw std::runtime_error("failure");
}

void Wrapper() {
    try {
        MakeHolder();
    } catch (const std::logic_error&) {
        // Не подходит по типу.
    }
}

// В main:
try {
    Wrapper();
} catch (const std::runtime_error& e) {
    std::cout << e.what() << '\\n';
}''',[('Очистка','IntHolder уничтожен. Его поле unique_ptr освобождает int.','green'),('Обработка','В main подходящий catch(runtime_error&) принимает ошибку.','blue')],'А если catch подошёл, но решить проблему не может?',size=27)
s=task(B,'Записать ошибку и передать её выше','В предыдущей задаче catch не подходил. Теперь внутренний catch подходит и умеет записать ошибку, но решение принимает внешний.','Записать сообщение и сохранить исходный объект исключения.','Нужно продолжить распространение уже пойманной ошибки, а не создать другую.','Используем повторный throw без выражения.')
s=codepair(B,'throw; повторно бросает исходное исключение','''try {
    try {
        throw std::runtime_error("disk error");
    } catch (const std::runtime_error& e) {
        std::cout << e.what() << '\\n';
        throw; // тот же объект
    } catch (...) {
        // Повторный throw сюда не попадёт.
    }
} catch (const std::exception& e) {
    std::cout << e.what() << '\\n';
}''',[('Внутренний catch','Записывает сообщение. Повторный throw продолжает поиск снаружи.','amber'),('Внешний catch','Получает тот же объект runtime_error через базовый тип.','green')],'Как не потерять производную часть при перехвате?',size=25)
s=task(B,'Сохранить конкретный тип исключения','Наш класс SpecialException наследуется от std::exception; what() возвращает собственное сообщение. Его объявление содержит noexcept: исключение не должно выйти наружу.','Поймать ошибку общим обработчиком, но получить сообщение исходного типа.','Сравним копирование базовой части и ссылку на исходный объект.','Посмотрим, что происходит с производным объектом.')
s=Slide(B,'Свой класс переопределяет виртуальный what()','Сравним копию базового объекта и ссылку на производный.','КОД')
s.code(64,184,1472,330,'''class SpecialException : public std::exception {
public:
    const char* what() const noexcept override {
        return "SpecialException";
    }
};''','examples/09-catch-reference-of-value.cpp',31)
s.box(64,536,716,245,'std::exception','База предоставляет общий виртуальный метод what().','blue')
s.box(820,536,716,245,'SpecialException','Производный класс возвращает своё сообщение. noexcept — небросающий контракт метода.','purple')
s=Slide(B,'Перехват по значению теряет производную часть','В what() уже встретился noexcept. Что обещает этот контракт?','КОД')
s.code(64,180,716,525,'''try {
    throw SpecialException{};
} catch (std::exception e) {
    // Копия только базовой части.
    std::cout << e.what() << '\\n';
}''','По значению · slicing',26)
s.code(820,180,716,525,'''try {
    throw SpecialException{};
} catch (const std::exception& e) {
    // Ссылка на исходный объект.
    std::cout << e.what() << '\\n';
}''','По ссылке · полиморфизм',26)
s.note('Результат: слева базовое сообщение, справа SpecialException. Обычно ловим исключения по const-ссылке.','green')
# noexcept
s=task(C,'Сообщить, что операция не бросает наружу','В SpecialException::what() увидели noexcept. Хотим дать вызывающему коду гарантию: функция не выпустит исключение наружу.','Выразить это требование в объявлении функции и понять последствия его нарушения.','Метод what() уже объявлен noexcept. Алгоритмы тоже используют этот контракт, например vector при переносе элементов.','Проверим поведение noexcept на простом коде.')
s=codepair(C,'noexcept — обещание, а не запрет throw','''void Fail() {
    throw std::runtime_error("failure");
}

void Foo() noexcept {
    Fail(); // исключение выходит из Foo
}

// В main:
try {
    Foo();
} catch (...) {
    // Не выполнится.
}''',[('Нарушение','Если исключение покидает Foo, вызывается std::terminate.','red'),('Допустимо','Бросить и поймать исключение внутри Foo. Внешний контракт соблюдён.','green')],'Зачем это обещание нужно контейнеру vector?',size=27)
s=task(C,'Перенести элементы в новый буфер vector','Вектор содержит A и B. reserve(capacity()+1) просит увеличить текущую ёмкость и требует новый буфер.','Перенести оба объекта. Если перенос не удался, по возможности сохранить исходное состояние.','Перемещение изменяет источник. Что если второй move бросит?','Рассмотрим два буфера до и после попытки.')
def buffers(title,nxt,rows,note):
    s=Slide(C,title,nxt,'СОСТОЯНИЕ ПАМЯТИ')
    for i,(label,old,new,kind) in enumerate(rows):
        x=64+i*507; w=458; s.rect(x,184,w,476,WHITE,LINE)
        s.para(x+20,227,label,w-40,29,'title',INK,maxh=80)
        for yy,caption,vals in [(320,'Старый буфер',old),(486,'Новый буфер',new)]:
            s.text(x+20,yy-17,caption,25,'title',MUT)
            for j,(v,c) in enumerate(vals):
                xx=x+20+j*211; s.rect(xx,yy,195,86,PALETTE[c][0],r=10);s.text(xx+97,yy+55,v,32,'mono',PALETTE[c][1],anchor='middle')
        if i<2:s.arrow(x+w+5,425,x+w+43,425)
    s.note(note,'amber' if 'брос' in title else 'blue')
    return s
buffers('Если move бросает, откат не всегда возможен','Что меняет гарантия noexcept?',[
('1. До переноса',[('A','blue'),('B','blue')],[('—','gray'),('—','gray')],'blue'),('2. Первый move',[('?','amber'),('B','blue')],[('A','green'),('—','gray')],'blue'),('3. Второй move бросил',[('?','red'),('?','amber')],[('A','green'),('—','gray')],'red')],'? — состояние источника могло измениться. Восстановить A и B без дополнительных гарантий нельзя.')
buffers('Небросающий move: перенос можно завершить','А если move не обещает отсутствие исключений?',[
('1. До переноса',[('A','blue'),('B','blue')],[('—','gray'),('—','gray')],'blue'),('2. Первый move',[('?','amber'),('B','blue')],[('A','green'),('—','gray')],'blue'),('3. Второй move',[('?','gray'),('?','gray')],[('A','green'),('B','green')],'green')],'После успешного переноса старый буфер освобождается. Если выделение нового буфера не удалось, старый ещё не изменён.')
buffers('Копирование сохраняет исходные объекты','Проверим выбор copy или move в программе.',[
('1. До копирования',[('A','blue'),('B','blue')],[('—','gray'),('—','gray')],'blue'),('2. Первая копия',[('A','blue'),('B','blue')],[('A','green'),('—','gray')],'blue'),('3. Вторая копия бросила',[('A','green'),('B','green')],[('—','gray'),('—','gray')],'green')],'Созданная копия уничтожена, новый буфер освобождён. Старый vector сохраняет A и B.')
s=codepair(C,'Проверяем выбор конструктора vector','''// Holder<SafeMove> — учебный тип.
Holder(Holder&& other) noexcept(SafeMove)
    : value(std::move(other.value)) {
    ++moves;
}

Holder(const Holder& other)
    : value(other.value) {
    ++copies;
    if (fail_copy && copies == 2) {
        throw std::runtime_error("second copy failed");
    }
}''',[('SafeMove = true','Обычно vector выбирает move; перенос завершается.','green'),('SafeMove = false','Если copy доступен, обычно выбирается copy. Вторая копия бросает, A и B остаются.','amber')],'Посмотрим, какая операция запускает перенос.',size=25)
s=codepair(C,'reserve запускает перенос существующих элементов','''// v содержит два объекта: A и B.
const auto old_capacity = v.capacity();
try {
    // Новый буфер обязателен.
    v.reserve(old_capacity + 1);
} catch (const std::exception& e) {
    std::cout << e.what() << '\\n';
}
// Сравниваем счётчики moves и copies.''',[('Небросающий move','В типичной реализации: 2 move, 0 copy. vector: A B.','green'),('Потенциально бросающий move','Доступна копия: отказ второй копии, vector остаётся A B.','amber')],'Как вычислить noexcept из свойств типа?',size=27)
s=task(C,'Объявить контракт шаблонной функции','Make<T>() создаёт T{}. Для одного типа конструктор не бросает, для другого может бросить.','Объявить ровно тот контракт, который гарантирует конкретный тип.','Не хотим безусловно обещать noexcept для всех T.','Воспользуемся оператором noexcept.','Make<T>()')
s=Slide(C,'Два значения одного слова noexcept','Объект может не успеть создаться. Проверим, что RAII очищает в этом случае.','КОД')
s.code(64,184,1472,196,'''template<class T>
T Make() noexcept(noexcept(T{})) {
    return T{};
}''','examples/12-conditional-noexcept.cpp',29)
s.box(64,408,716,266,'Внутренний noexcept','Оператор: проверяет, может ли выражение T{} бросить. Не выполняет выражение.','blue','noexcept(T{})')
s.box(820,408,716,266,'Внешний noexcept','Спецификатор функции: если условие true, исключение не должно выйти наружу.','green','noexcept(условие)')
s.note('Внутренняя проверка вычисляется при компиляции; внешнее noexcept задаёт контракт конкретной инстанциации Make<T>.','blue')
# safety
s=task(D,'Конструктор не завершился','Pair содержит first, second, third. При создании second возникает исключение.','Освободить уже полученные ресурсы, хотя целый объект Pair не создан.','Какие деструкторы вызываются, а какие нет?','Разберём порядок создания полей.')
s=Slide(D,'Уничтожаются только завершённые подобъекты','Что если сама очистка пытается бросить исключение?','КОД')
s.code(64,180,790,590,'''struct ThrowHolder {
    Holder inside{"ThrowHolder.inside"};

    ThrowHolder() {
        throw std::runtime_error(
            "construction failed");
    }
};

struct Pair {
    Holder first{"Pair.first"};
    ThrowHolder second;
    Holder third{"Pair.third"};
};''','examples/13-throw-constructor.cpp · существенное',26)
s.box(890,180,646,220,'Успели создать','first и second.inside. Тело конструктора second бросает.','blue')
s.box(890,420,646,320,'Раскрутка','Сначала уничтожается second.inside, затем first. Деструкторы целых second и Pair не вызываются; third не создан.','green')
s=task(D,'Деструктор сам сообщает об ошибке','Во время освобождения ресурса может возникнуть ошибка. Попробуем выбросить её из деструктора.','Не допустить аварийного завершения при раскрутке стека.','Что случится, если первое исключение уже распространяется?','Сравним обычный выход и раскрутку.')
s=Slide(D,'Исключение из деструктора при раскрутке → terminate','Мы выяснили, как очищать ресурсы. Но как сохранить состояние уже живого объекта?','КОД')
s.code(64,180,1472,184,'''~Holder() noexcept(false) {
    throw std::runtime_error("cleanup failed");
}''','Намеренно ошибочный дизайн · examples/14-bad-destructor.cpp',30)
s.box(64,390,716,270,'Обычный выход','Если деструктор явно noexcept(false), исключение можно поймать.','amber')
s.box(820,390,716,270,'Уже идёт раскрутка','Если исключение покидает вызванный при раскрутке деструктор, std::terminate.','red')
s.note('Не выпускаем исключения из деструкторов; ошибку закрытия сообщаем отдельной операцией Close().','green')
s=task(D,'Изменить заказ, не испортив его','Заказ: name=old, quantity=1. Название непустое, количество неотрицательное.','Установить name=new, quantity=2. При ошибке сохранить допустимое состояние.','Должен ли заказ после отказа быть точно таким же, каким был до вызова?','Basic: состояние допустимо. Strong: при отказе состояние не изменилось. Сравним на коде.')
s=codepair(D,'Basic guarantee: состояние остаётся допустимым','''void UpdateBasic(Order& order, bool fail) {
    order.quantity = 2;
    // Исходный объект уже изменён.
    if (fail) {
        throw std::runtime_error(
            "cannot update name");
    }
    order.name = "new";
}''',[('До вызова','name = old, quantity = 1.','blue'),('После отказа','name = old, quantity = 2. Инварианты сохранены, но значение изменилось.','amber')],'Strong guarantee: изменим копию, затем без исключений зафиксируем результат (commit).',size=27)
s=codepair(D,'Strong guarantee: подготовка и фиксация','''void Order::Swap(Order& other) noexcept {
    name.swap(other.name); // обычный allocator
    std::swap(quantity, other.quantity);
}

void UpdateStrong(Order& order, bool fail) {
    // Оригинал пока не трогаем.
    Order draft = order;
    UpdateBasic(draft, fail);

    // Все бросающие операции позади.
    order.Swap(draft); // noexcept
}''',[('Если ошибка','draft уничтожается, order остаётся old, 1.','green'),('Если успех','Swap меняет name и quantity без исключения. order становится new, 2.','green')],'Сформулируем гарантии, которые дают оба варианта.',size=27)
s=Slide(D,'Три разных гарантии операции','Мы знаем, как обрабатывать сбой. Осталось сравнить цену return и throw.')
s.flow([('Nothrow','Исключение не выходит из операции. Пример: небросающий Swap.','blue'),('Basic','Ресурсы не потеряны, инварианты сохранены. Значение может измениться.','amber'),('Strong','При исключении наблюдаемое состояние остаётся прежним.','green')],h=355,arrows=False)
s.note('Strong требует возможности отката или небросающего commit; необратимые внешние действия могут этому мешать.','gray')
# perf / alt
s=task(E,'Сравнить стоимость двух механизмов','Одинаковая функция вычисляет input+1. Отрицательный вход означает ошибку.','Измерить код возврата и throw на одинаковых входных данных при 0%, 1%, 100% ошибок.','Сравниваем одинаковый объём работы, а не вывод на экран.','Сравним обычный путь и путь ошибки при разной частоте отказов.')
s=Slide(E,'Обычный путь и путь ошибки стоят по-разному','Частый ожидаемый отказ: можно ли вернуть причину без броска исключения?','ДЕМОНСТРАЦИЯ')
s.code(64,180,716,340,'''int WithCode(int input) noexcept {
    if (input < 0) {
        return -1;
    }
    return input + 1;
}''','Код возврата',27)
s.code(820,180,716,340,'''int WithThrow(int input) {
    if (input < 0) {
        throw std::runtime_error("bad input");
    }
    return input + 1;
}''','Исключение',25)
s.rect(64,538,836,248,WHITE,LINE,r=12)
s.text(88,577,'Одинаковые входные данные · 200 000 значений',27,'title',ACC,maxw=788)
for i,(pct,desc,c) in enumerate([('0 %','Нет ошибок','blue'),('1 %','Редкие ошибки','amber'),('100 %','Каждый ввод — ошибка','red')]):
    x=88+i*265
    s.rect(x,600,246,112,PALETTE[c][0],r=10)
    s.text(x+123,643,pct,34,'title',PALETTE[c][1],anchor='middle')
    s.para(x+12,677,desc,222,22,'body',INK,maxh=62)
s.text(88,753,'Сравниваем время и контрольные суммы.',25,'body',MUT)
s.box(930,538,606,248,'Почему ошибка дороже?','throw создаёт объект, ищет обработчик и выполняет очистку. Успешный путь зависит от компилятора.','amber')
s=task(FSEC,'Ожидаемый отказ — часть результата','Бенчмарк показал, что частый throw может быть дорог. При разборе ввода отказ — нормальный исход: текст может не быть числом.','Вернуть число или причину отказа, не требуя throw для обычной проверки ввода.','Как выразить разные исходы прямо в типе результата?','Сравним код возврата, optional и variant.')
s=Slide(FSEC,'Тип результата может описывать ошибку','Parse использует from_chars: переводит текст в число и возвращает позицию окончания и код ошибки.')
s.flow([('Код возврата','Число или −1. Нужно знать соглашение.','amber','int'),('Есть / нет','optional хранит число или ничего (nullopt). Причина отказа не сохранена.','blue','std::optional<int>'),('Значение / ошибка','variant хранит ровно один из указанных типов: число или Error. Причина отказа известна.','green','std::variant<int, Error>')],h=370,arrows=False)
s.note('В C++23 для пары «значение или ошибка» есть std::expected<T,E>. Здесь проект использует C++20.','gray')
s=Slide(FSEC,'Parse возвращает значение либо причину ошибки','get_if<T> проверяет, хранится ли T, и возвращает указатель либо nullptr. Используем его для проверки результата.','КОД')
s.code(64,180,496,285,'''enum class Error {
    Invalid,
    OutOfRange
};

using Result =
    std::variant<int, Error>;''','Тип результата',25)
s.code(586,180,950,605,'''Result Parse(std::string_view text) {
    if (text.empty()) {
        return Error::Invalid;
    }
    int value{};
    auto [end, ec] = std::from_chars(
        text.data(), text.data() + text.size(), value);
    if (ec == std::errc::result_out_of_range) {
        return Error::OutOfRange;
    }
    if (ec != std::errc{} || end != text.data() + text.size()) {
        return Error::Invalid;
    }
    return value;
}''','examples/17-error-values.cpp',25)
s.box(64,485,496,145,'Успех','В variant хранится int.','green')
s.box(64,647,496,138,'Отказ','В variant хранится Error.','amber')
s=codepair(FSEC,'Вызывающий код различает два исхода','''const auto result = Parse("42");
if (const auto* n = std::get_if<int>(&result)) {
    std::cout << *n << '\\n';
} else {
    // Здесь хранится причина ошибки.
    auto error = std::get<Error>(result);
    std::cout << (error == Error::Invalid
        ? "invalid" : "out of range") << '\\n';
}''',[('Корректный ввод','42 → хранится int; указатель от get_if не равен nullptr.','green'),('Некорректный ввод','oops → Invalid; слишком большое число → OutOfRange.','amber')],'Подведём итог: какой инструмент за что отвечает?',size=26)
s=Slide(FSEC,'Ошибка, ресурсы и состояние — разные задачи','Детали реализации и дополнительные задачи — во втором README.','ИТОГ')
s.box(64,180,716,235,'Передать ошибку','throw / catch — отделяем ошибку от обычного пути; variant — ошибка в типе результата.','blue')
s.box(820,180,716,235,'Освободить ресурс','RAII — деструктор владельца выполняется при выходе из области.','green')
s.box(64,435,716,235,'Объявить контракт','noexcept — вызывающий код может рассчитывать на отсутствие выходящего исключения.','purple')
s.box(820,435,716,235,'Сохранить состояние','Basic / strong / nothrow — разные гарантии операции при отказе.','amber')
# Файлы сопровождают весь разбор задачи, не только слайды с кодом.
# Индексы после введения определения, иерархии и синтаксиса.
source_ranges=[
    (1,7,'examples/01-error-flow.cpp'),
    (8,9,'examples/01-error-flow.cpp'),
    (10,10,'examples/02-standard-exception.cpp'),
    (11,11,'examples/01-error-flow.cpp'),
    (12,14,'examples/01-error-flow.cpp'),
    (15,16,'examples/03-exception-object.cpp'),
    (17,18,'examples/04-order-matters.cpp'),
    (19,27,'examples/05-long-exception.cpp'),
    (28,30,'examples/06-new-and-unwinding.cpp'),
    (31,33,'examples/07-destructors-and-catch.cpp'),
    (34,35,'examples/08-rethrow-multi-catch.cpp'),
    (36,38,'examples/09-catch-reference-of-value.cpp'),
    (39,40,'examples/10-lier.cpp'),
    (41,46,'examples/11-move-noexcept.cpp'),
    (47,48,'examples/12-conditional-noexcept.cpp'),
    (49,50,'examples/13-throw-constructor.cpp'),
    (51,52,'examples/14-bad-destructor.cpp'),
    (53,56,'examples/15-guarantees.cpp'),
    (57,58,'examples/16-performance.cpp'),
    (59,62,'examples/17-error-values.cpp'),
]
assert len(slides)==63, len(slides)
for s in slides:
    s.sources=[file for lo,hi,file in source_ranges if lo<=s.n<=hi]
    if s.n==27: s.sources.append('tools/unwind.gdb')
    if s.n==9: s.sources.append('examples/02-standard-exception.cpp')
    for file in s.sources: assert (ROOT/file).is_file(),file
    if s.sources:
        s.rect(64,144,1472,29,WHITE,LINE,r=6)
        s.text(78,165,'КОД:  '+ '   ·   '.join(s.sources),19,'mono',ACC,maxw=1440)
    s.save()
header='''# Errors in C++ · исключения и безопасность программы

Визуальный конспект · C++20 · 1 ч 20 мин. Слайды читаются сверху вниз, переход внизу каждого слайда объясняет следующую тему. Синим отмечены исходные данные и нейтральные действия, зелёным — корректный результат или освобождение ресурса, янтарным — условие или риск, красным — ошибка. Все ключевые фрагменты кода показаны на слайдах; полные программы доступны по ссылкам под соответствующими слайдами. Ссылки не нужны для понимания рассказа: они позволяют открыть целую программу и запустить её.

Сборка (из корня проекта):

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Debug
cmake --build build -j4
ctest --test-dir build --output-on-failure
```

Для практикума GDB используйте Debug-сборку и Linux x86-64; на macOS см. LLDB во втором README. Для намеренной утечки `run.sh ... leak` завершится с ненулевым кодом, если её обнаружит LSan.

Для бенчмарка: `cmake -S . -B build-release -DCMAKE_BUILD_TYPE=Release && cmake --build build-release --target performance`.

[Расширенный самоучитель](details/README.md) · `SEMINAR.html` — автономная версия для проектора.

### Порядок просмотра программ

Все исходники находятся в `examples/`, отсортированы по порядку первого появления в слайдах. Номера не являются номерами слайдов. Один файл может использоваться на нескольких слайдах. Цели CMake сохранили прежние имена.

| Файл | Тема | Цель CMake |
|---|---|---|
| [`01-error-flow.cpp`](examples/01-error-flow.cpp) | Коды возврата и исключения | `error_flow` |
| [`02-standard-exception.cpp`](examples/02-standard-exception.cpp) | Объект стандартного исключения | `standard_exception` |
| [`03-exception-object.cpp`](examples/03-exception-object.cpp) | Собственный класс исключения | `exception_object` |
| [`04-order-matters.cpp`](examples/04-order-matters.cpp) | Порядок catch | `order_matters` |
| [`05-long-exception.cpp`](examples/05-long-exception.cpp) | Раскрутка стека | `long_exception` |
| [`06-new-and-unwinding.cpp`](examples/06-new-and-unwinding.cpp) | Утечка и RAII | `new_and_unwinding` |
| [`07-destructors-and-catch.cpp`](examples/07-destructors-and-catch.cpp) | Деструкторы и несовпадающий catch | `destructors_and_catch` |
| [`08-rethrow-multi-catch.cpp`](examples/08-rethrow-multi-catch.cpp) | Повторный throw | `rethrow_multi_catch` |
| [`09-catch-reference-of-value.cpp`](examples/09-catch-reference-of-value.cpp) | Перехват по значению и ссылке | `catch_reference_of_value` |
| [`10-lier.cpp`](examples/10-lier.cpp) | Нарушение noexcept | `lier` |
| [`11-move-noexcept.cpp`](examples/11-move-noexcept.cpp) | Перенос элементов vector | `move_noexcept` |
| [`12-conditional-noexcept.cpp`](examples/12-conditional-noexcept.cpp) | Условный noexcept | `conditional_noexcept` |
| [`13-throw-constructor.cpp`](examples/13-throw-constructor.cpp) | Исключение в конструкторе | `throw_constructor` |
| [`14-bad-destructor.cpp`](examples/14-bad-destructor.cpp) | Исключение в деструкторе | `bad_destructor` |
| [`15-guarantees.cpp`](examples/15-guarantees.cpp) | Гарантии безопасности | `guarantees` |
| [`16-performance.cpp`](examples/16-performance.cpp) | Производительность | `performance` |
| [`17-error-values.cpp`](examples/17-error-values.cpp) | Типы результата | `error_values` |

Дополнительные примеры из второго README:

| Файл | Тема | Цель CMake |
|---|---|---|
| [`18-exception-ptr.cpp`](examples/18-exception-ptr.cpp) | Передача исключений между потоками | `exception_ptr_demo` |
| [`19-uncaught.cpp`](examples/19-uncaught.cpp) | uncaught_exceptions | `uncaught_demo` |

'''
parts=[header];prev=None
for s in slides:
    if s.section!=prev: parts.append(f'\n## {s.section}\n');prev=s.section
    parts.append(f'\n![{s.n:02d}. {s.title}](images/seminar/{s.n:02d}.svg)\n')
    if s.sources:
        parts.append('\nКод для разбора: '+ ' · '.join(f'[`{file}`]({file})' for file in s.sources)+'\n')
    if s.code_blocks:
        parts.append('\n<details>\n<summary>Код с этого слайда (копировать)</summary>\n\n')
        for label,src in s.code_blocks:
            parts.append(f'{label}\n\n```'+('text' if label.startswith(('Фактический','Debug-сборка','Release-сборка')) else 'cpp')+f'\n{src}\n```\n\n')
        parts.append('</details>\n')
(ROOT/'README.md').write_text(''.join(parts))
print(f'{len(slides)} slides')
