#!/usr/bin/env python3
"""Two Knocks. An original silent short for a terminal.

Run with Python 3.8 or later. No downloads or extra packages.
    python Two-Knocks.py
    python Two-Knocks.py --frame 30.25
    python Two-Knocks.py --text

For the wide staging use a terminal of at least 160 columns by 45 rows.
Smaller windows use compact art. Press Ctrl+C to leave at any time.
The 92-second timeline lives in compose() and script. The color names
below are one-character swatches so the ASCII drawings stay readable.
"""

import argparse
import os
import random
import shutil
import sys
import time
from math import sin, cos, pi, sqrt

W,H=160,48
B=(6,11,22)
D=(21,33,54)
E=(32,52,77)
F=(50,76,103)
G=(69,101,132)
I=(102,139,166)
J=(143,179,198)
K=(186,213,218)
L=(220,231,222)
M=(255,238,201)
N=(255,210,136)
O=(255,174,88)
P=(213,132,72)
Q=(166,100,66)
R=(104,68,61)
S=(65,49,53)
T=(74,144,148)
U=(140,206,194)
V=(219,155,119)

def clamp(z,low=0,high=1):return min(high,max(low,z))

def smooth(z):
    z=clamp(z)
    return z*z*(3-2*z)

def mix(a,b,x):
    x=clamp(x)
    return tuple(round(u+(v-u)*x) for u,v in zip(a,b))

def fade(c,x):return mix(B,c,x)

def ramp(t,l,h,d=.35):return min(smooth((t-l)/d),smooth((h-t)/d))

def new():
    global grid,col,caption,capbright
    grid=[[32]*W for _ in range(H)]
    col=[[B]*W for _ in range(H)]
    caption=''; capbright=1.

def p(x,y,c,color=J):
    if 0<=x<W and 0<=y<H:
        grid[y][x]=ord(c)
        col[y][x]=color

def line(x,y,s,color=J,solid=True):
    if y<0 or y>=H:return
    left=max(0,x);right=min(W,x+len(s))
    if left>=right:return
    s=s[left-x:right-x]
    if solid:
        grid[y][left:right]=map(ord,s)
        col[y][left:right]=[color]*(right-left)
    else:
        for i,c in enumerate(s):
            if c!=' ':p(left+i,y,c,color)

def stamp(x,y,rows,color=J,solid=False):
    for i,r in enumerate(rows.strip('\n').splitlines() if isinstance(rows,str) else rows):
        line(x,y+i,r,color,solid)

def center(x,y,s,color=J,solid=True):line(x-len(s)//2,y,s,color,solid)

def rect(x,y,w,h):
    for j in range(max(0,y),min(y+h,H)):
        line(x,j,' '*w,B)

def box(x,y,w,h,color,corner='+',top='-',side='|'):
    line(x,y,corner+top*(w-2)+corner,color)
    for r in range(1,h-1):line(x,y+r,side+' '*(w-2)+side,color)
    line(x,y+h-1,corner+top*(w-2)+corner,color)

def shade(x1,y1,x2,y2,v):
    for j in range(y1,y2):
        for i in range(x1,x2):
            if grid[j][i]!=32:
                col[j][i]=fade(col[j][i],v)

def cast(x,y,r,c,a):
    x1=max(0,int(x-r));x2=min(W,int(x+r+1))
    y1=max(0,int(y-r*.58));y2=min(H,int(y+r*.58+1))
    if x1>=x2 or y1>=y2:return
    for j in range(y1,y2):
        for i in range(x1,x2):
            u=a*max(0,1-sqrt((i-x)**2+((j-y)*1.78)**2)/r)
            if u>0 and grid[j][i]!=32:
                col[j][i]=mix(col[j][i],c,u)

def sprinkle(t,seed=5,ymin=1,ymax=26,count=195,wind=0):
    a=random.Random(seed)
    for i in range(count):
        x=round((a.uniform(0,W)+wind*t)%W)
        y=a.randrange(ymin,ymax)
        c=a.choice(".........'...+..*..")
        f=clamp(a.uniform(.2,.82)+.31*sin(a.uniform(.7,1.9)*t+i*20))
        if f>.92 and i%2==0:c='+'
        p(x,y,c,fade(a.choice((J,K,N,I)),f))

def moon(x,y,r):
    for j in range(-r,r+1):
        for i in range(-r*2,r*2+1):
            z=sqrt(i*i+(j*1.83)**2)/r
            if z<=1:
                k=sin(i*1.5+j)+cos(j*3-i*.4)+sin(i*1.9-j*1.7)
                p(x+i,y+j,"8%#@M&"[int(k*3)%6] if z<.86 else ("o" if z>.96 else "O"),mix(N,M,.72+.145*k))
            elif z<1.6 and (j*17+i*11)%7==0:p(x+i,y+j,'.',fade(O,.86-(z-1)))
    cast(x,y,r*1.8,N,.14)

def pine(x,b,h,c,light=None,seed=0):
    a=random.Random(x*106+b*29+seed)
    if not light:light=c
    for k in range(min(55,h)):
        y=b-h+k
        if k==0:p(x,y,'^',light);continue
        width=int((.65+k*.55)*(.78+(k%4)*.11))
        if k>=h-1:width=int(h/15)
        if width==0:p(x,y,'|',c);continue
        for i in range(-width,width+1):
            if i==0:ch=a.choice('|lA')
            elif i==-width:ch='/'
            elif i==width:ch='\\'
            elif i<0:ch=a.choice('/|/7VYA^*')
            else:ch=a.choice('\\|\\YVA^*')
            tint=(.7 if abs(i)==width else a.uniform(0,.52)) if i<0 else a.uniform(0,.2)
            p(x+i,y,ch,mix(c,light,tint))
    p(x,b,'|',c)

def hills(t,y0=20,offset=0):
    a=random.Random(741)
    for layer in range(3):
        for x in range(W):
            i=x+layer*11+offset
            base=y0+round(layer*3.3+2.6*sin(i*.073)+1.2*sin(i*.135+2)+.5*sin(i*.27)+.6*abs(sin(i*1.8)))
            for y in range(base,min(H,y0+16)):
                edge=(y==base)
                c=(F,G,I)[layer] if edge else (D,E,F)[layer]
                ch=a.choice("^/\\^_.-") if edge else a.choice("'.:,/\\^ ' ..,")
                p(x,y,ch,fade(c,a.uniform(.63,1)))

def ground(base,seed=18,deep=7):
    a=random.Random(seed)
    for x in range(W):
        y=base(x)
        rect(x,y,1,H-y)
        p(x,y,a.choice('___.-~'),fade(K,a.uniform(.49,.91)))
        for j in range(1,deep):
            if a.random()<(1-j/deep)*.85:
                p(x,y+j,a.choice("_.:-,~'=. "),fade(J,a.uniform(.32,.95)*(1-j/deep)**.76))

def cottage(x,y,t,left=1,right=1):
    a=random.Random(252)
    for j in range(0,13):
        f=y-21+j
        if j==0:
            line(x-1,f,'__',L);continue
        w=round(j*2.35)
        line(x-w,f,'/ '+' '*max(0,w*2-3)+' \\',K)
        if j>=2:
            line(x-w+2,f,'/|'+' '*(w*2-7)+'|\\',I)
            p(x-w+3,f,'/',J);p(x+w-3,f,'\\',J)
        if j>2:
            for i in range(-w+4,w-3):
                p(x+i,f,a.choice('::.=--:=*'),fade(G,a.uniform(.43,.92)))
    for j in range(9):
        line(x-24,y-8+j,'||'+(':=--.-.='*6)[:45]+'||',F)
        p(x-24,y-8+j,'|',K);p(x+24,y-8+j,'|',I)
    for i in range(-29,30):
        p(x+i,y-9,'=' if abs(i)<28 else '+',I)
        p(x+i,y,'#' if i%4==0 else '=',G)
    box(x+13,y-19,6,6,I,'+','=')
    line(x+12,y-19,'[______]',J)
    for j in range(4):line(x+14,y-18+j,'--:-' if j%2 else '-:--',G)
    for k in range(11):
        u=(k+.8*t)%11
        xx=round(x+16+u*.88+sin(u*1.1-.85*t)*1.6)
        center(xx,y-20-int(u),['. ~','( )',' ) ','(  .',"'~."][int(k)%5],fade(J,.9-.08*u),False)
    box(x-3,y-16,7,5,G)
    for k in range(3):line(x-2,y-15+k,'::|::',J if k==1 else F)
    line(x-4,y-11,'=========',I)
    box(x-4,y-7,9,8,I)
    for i in range(1,7):line(x-3,y-i,'|  :  |',G)
    p(x+2,y-3,'o',N)
    for cx,v in ((x-15,left),(x+15,right)):
        box(cx-5,y-7,11,6,J)
        for k in range(4):
            line(cx-4,y-6+k,'%%%%|%%%%',mix(E,N,v))
            p(cx,y-6+k,'|',mix(G,R,v))
        line(cx-5,y-5,'|----+----|',mix(I,R,v))
        line(cx-6,y-2,'[===========]',I)
        cast(cx,y-5,15,O,.44*v)
    line(x-6,y+1,'[=============]',J)
    line(x-8,y+2,'[=================]',G)
    for i in range(4):
        center(x-2+i*i,y+3+i,'.'+' '*int(5+i*2)+'-',fade(I,1-i*.22))

def house(t,opening=False,left=.95,right=.95):
    sprinkle(t,wind=-.28)
    if not opening:
        moon(127,8,7)
        for k in (0,1):
            v=clamp(.65+.29*sin(t*2.1-k))
            center(76+8*k,6+k*2,'-+-',fade(M,v))
            for j in [-1,1]:p(76+8*k,6+k*2+j,'|',fade(N,.75*v))

    hills(t,21)
    a=random.Random(13)
    for x in range(2,159,3):pine(x,31+round(sin(x*.07)),a.randint(5,12),E,G)
    base=lambda x:round(31.3+1.6*cos((x-76)*.057)+.52*sin(x*.13))
    ground(base,3,7 if not opening else 14)
    for x,h in [(32,15),(41,10),(124,12),(131,18),(114,7),(48,6)]:
        pine(x,base(x)+1,h,F,J)
    cottage(80,33,t,left,right)
    for x,h in [(2,21),(27,12),(22,18),(10,32),(143,23),(152,34),(159,25),(136,15)]:
        pine(x,base(x)+3,h,E,I)
    for x in (4,13,22,32,41,50,59,103,112,121,130,139,148,157):
        h=base(x)+3
        stamp(x-1,h-3,['^','||','||','||'],G)
        line(x+1,h-2,'========',F)
    for i in range(66):
        x=int((a.random()*W+1.9*t+2*sin(.93*t+i))%W)
        y=int((a.random()*40+a.uniform(1,2.1)*t)%40)
        if opening and 24<x<131 and 2<y<14:continue
        p(x,y,'*' if i%13==0 else '.',fade(K,a.uniform(.44,1)*clamp((40-y)*.34)))

def lettering(t):
    alphabet={
    'T':['#########','## ### ##','#  ###  #','   ###','   ###','   ###','  #####'],
    'W':['###    ###','##      ##','##  ##  ##','##  ##  ##','## #### ##',' ########','  ##  ##'],
    'O':['  #####',' ### ###','###   ###','###   ###','###   ###',' ### ###','  #####'],
    'K':['####  ###',' ##  ##',' ## ##',' ####',' ## ##',' ##  ##','####  ###'],
    'N':['###   ###',' ###   #',' ####  #',' ## ## #',' ##  ###',' ##   ##','####   #'],
    'C':['  ##### #',' ###  ###','###     #','###','###     #',' ###   #','  #####'],
    'S':[' ###### #','###   ###','###     #','  #####','#     ###','###   ###','# ######'],
    ' ':['   ']*7}
    x=29
    rect(27,2,106,10)
    for k in 'TWO KNOCKS':
        letter=alphabet[k]
        for j,r in enumerate(letter):
            for i,ch in enumerate(r):
                if ch!=' ':
                    p(x+i+1,5+j,'+',R)
        for j,r in enumerate(letter):
            for i,ch in enumerate(r):
                if ch!=' ':
                    p(x+i,4+j,'M' if (i+j)%3 else '#',mix(M,O,j/8))
        x+=max(map(len,letter))+2
    shade(27,2,135,12,min(1,.7+t*1.1))

def cemetery(t,older):
    sprinkle(t,ymax=19,count=113)
    moon(44,10,9)
    hills(t,21,6)
    a=random.Random(44)
    for i in range(0,160,4):pine(i,31,a.randint(5,11),E,G)
    base=lambda x:round(31.3-1.6*cos((x-76)*.054)+.5*sin(x*.13))
    ground(base,44,7)
    for x,h in [(2,21),(14,30),(23,17),(151,25),(138,22),(159,28),(125,13)]:
        pine(x,base(x)+2,h,F,J)
    for i in range(5):
        x=round(114-t*3.1+8*i)
        y=round(6+i*1.65-1.1*t+.6*sin(i+t))
        center(x,y,["\\v/","-v-","/v\\","-v-"][int(t*4.2+i)%4],I)
    # stone and offerings
    for x in ([51,71] if older else [51]):
        y=base(x)-11
        rect(x-7,y+2,15,10)
        stamp(x-7,y,r"""
    .-----.
  .'       '.
 /           \
|             |
|             |
|             |
|             |
|             |
|             |
|             |
|_____________|
[=============]""",J)
        for i in range(3,10):
            line(x-6,y+i,':.',F);p(x+6,y+i,':',G)
        stamp(x-2,y+2,['  |','--+--','  |','  |'],K)
        center(x,y+7,'MOTHER' if x==51 else 'FATHER',L)
        center(x,y+8,'-.-',G)
        if older and x==51:shade(x-8,y,x+8,y+12,.68)
        stamp(x-6,y+9,['  *  .@.','@. \\ / *'," \\ /| /","  '---"],U)
        for u,v in [(2,0),(6,0),(0,1),(7,1)]:p(x-6+u,y+9+v,'*',N)
    # two figures, seen from the back
    x=89; y=base(x)-19
    stamp(x-8,y,r"""
      .---.
     /#####\
    |#######|
    (#######)
     \#####/
     [=====]
   .-':::::'-.
  /:::::::::::\
 /::/:::::::\::\
|::|:::::::::|::|
|::|:::::::::|::|
|::|:::::::::|::|
|__|:::::::::|__|
 ()|:::::::::| ()
  /:::::::::::\
 /_____________\
    |##| |##|
    |##| |##|
    |##| |##|
   [___] [___]""",K)
    for j in range(20):
        for i in range(x-9,x+9):
            c=chr(grid[y+j][i])
            if c in '#:':col[y+j][i]=F if j<5 else G
    for j in (5,6):line(x-3,y+j,'[=====]' if j==5 else '=======',O)
    if older:
        line(x-2,y-1,'_/',O)
        for k in (1,2,3,4):
            for i in range(-4,5):
                if grid[y+k][i+x]==35:col[y+k][i+x]=Q
    else:
        for i in range(-3,4):
            if grid[y+2][i+x]==35:col[y+2][i+x]=I
    y+=8
    stamp(x+9,y,r"""
    .-.
  .-===-.
 /=======\
 [_______]
  (#####)
 .-=====--.
 /::/:::\::\
/::/:::::\_\
^ /:::::::\()
 /_________\
  |__| |__|
  [__] [__]""",N,False)
    for j in range(y+5,y+10):
        for i in range(x+9,x+22):
            if grid[j][i]==58:col[j][i]=Q
    if older:
        line(x+10,y+4,'{(#####)}',P)
        line(x+9,y+5,' *-=====--*',O)
    stamp(95,y+5,["\\ \\   /", " \\_)_/ ", "   \\/ "],M,True)
    for i in range(48):
        x=int((a.random()*W+1.25*t+sin(t+i))%W)
        y=int((a.random()*40+a.uniform(1,2.1)*t)%40)
        if 28<y or 39<x<114 and y>9:continue
        p(x,y,'*' if i%10==0 else '.',fade(K,a.uniform(.44,1)))

def window(x,y,t):
    box(x,y,21,13,I,'+','=')
    box(x+1,y+1,19,11,G)
    for k in range(24):
        u=(k*43.23+1.4*t)%17;v=(k*19.89+1.74*t)%9
        p(x+2+int(u),y+2+int(v),'.' if k%4 else '*',fade(K,.55+.35*sin(t+k)))
    for k in range(2,11):p(x+10,y+k,'|',I)
    line(x,y+6,'+---------+---------+',J)
    line(x-2,y+13,'[=======================]',I)
    for k in range(13):
        w=int(1+abs(k-7)*.64)
        line(x-2,y+k,'|'+':'*w+'/',G)
        line(x+21-w,y+k,'\\'+':'*w+'|',G)
    for z in [x-2,x+19]:line(z,y+7,'[==]',P)
    line(x-3,y,'o=========================o',J)

def lamp(x,y,lit):
    stamp(x-5,y,r"""
   _____
  /:::::\
 /:::::::\
/_________\
     |
    ( )
   [___]""",mix(G,N,lit))
    if lit>0:
        cast(x,y+3,23,N,lit*.74)
        for k in [1,2]:line(x-1-k,y+k,'#'*(3+2*k),mix(G,M,lit))

def table(x,y,w=15):
    box(x,y,w,8,G,'+','=')
    for k in (0,3):
        box(x+1,y+k+1,w-2,3,I)
        center(x+w//2,y+k+2,'(o)',P)
    for u in (x+1,x+w-3):line(u,y+8,'[]',I)
    line(x-1,y,'['+'='*w+']',J)

def kidface(x,y,t,girl=False,closed=False,talk=False):
    a=K if girl else N
    hair=O if not girl else U
    stamp(x-5,y,["  .-----.", " /#######\\","(###/ \\###)", "(#       #)","(         )"," \\       /","  '-----'"],a,True)
    stamp(x-5,y,['  .-----.',' /#######\\','(###/ \\###)',' #       #'],hair)
    if girl:
        stamp(x-8,y+2,[' o','{@}~','(v)',' V'],U)
        stamp(x+5,y+2,['  o','~{@}',' (v)','  V'],U)
    else:
        center(x-1,y-1,'_/',hair)
        p(x+4,y+1,'\\',a)
    blink=closed or (t*1.03+.1)%4.1<.19 or t%9.2<.15
    center(x,y+3,'-   -' if blink else 'o   o',M)
    if not closed:line(x+1,y+4,'.',V)
    p(x,y+5, ('o' if talk and sin(t*15)>.01 else '-') if not closed else '.',M)

def dadface(x,y,t,old=True,closed=False,talk=False):
    hair=J if old else O
    stamp(x-6,y,["   .------.","  /########\\"," /##/  \\####\\"," |#        #|","(|         |)"," |         |","  \\       /","   '-----'"],L,True)
    stamp(x-6,y,["   .------.","  /########\\"," /##/  \\####\\","  #        #"],hair)
    if not old:line(x-3,y-1,'_/',O)
    blink=closed or (t+.4)%4.7<.2 or (t+.9)%8.2<.2
    center(x,y+3, " /   \\ " if closed else '_    _',hair)
    center(x,y+4,'-    -' if blink else 'o    o',M)
    p(x,y+5,'L',V)
    if old:
        center(x,y+6,'(===^===)',J);center(x,y+7,'\\%###%/',I);center(x,y+8,"'---'",I)
    else:
        center(x,y+6,"o" if talk and sin(t*15)>.01 else "-",M)

def bed(x,y,w,a):
    # y at top
    for z in (x,x+w-2):
        line(z,y-1,'()',J)
        for j in range(0,14):line(z,y+j,'||',G)
        line(z,y+14,'[]',I)
    line(x+2,y,'='*(w-4),I)
    line(x+2,y+1,'-'*(w-4),F)
    for j in range(2,9):
        line(x+2,y+j,(' : |'*(w//4))[:w-4],E)
    u=2 if w>40 else 1
    for k in range(u):
        z=x+3+int((w-6)/u)*k
        m=(w-6)//u
        box(z,y+2,m-1,8,I,"+","~","|")
        line(z,y+2,'/'+'~'*(m-3)+'\\',I)
        line(z,y+3,'|('+' '*(m-5)+')|',G)
        line(z,y+8,'|('+' '*(m-5)+')|',G)

def quilt(x,y,w,a,b):
    line(x,y+8,'.'+'_'*(w-2)+'.',L)
    line(x,y+9,'/'+'-'*(w-2)+'\\',a)
    for j in range(3):
        line(x,y+10+j,'|'+' '*(w-2)+'|',a)
        for i in range(1,w-1):
            c=[' . /\\ . ','* <  > *',' . \\/ . '][j][(i+2)%8]
            p(x+i,y+10+j,c,b if c=='*' else a)
    line(x,y+13,'+'+'='*(w-2)+'+',J)

def wallpaper(t,late=False):
    for x in (4,82):
        width=74
        for y in range(3,34):
            line(x,y,'||',G);line(x+width-2,y,'||',G)
            if y%3==2:
                for j in range(4+(y%2)*4,width-2,8):p(x+j,y, '+' if y%2 else '.',E)
        for y in (2,3,19,33,34):line(x,y,'+'+'-='*36+'+',G if y in (3,33) else E)
        for j in range(4):
            line(x+2,4+j,' '*max(3-j,0)+'//',F)
            line(x+width-7+j,4+j,'\\\\',F)
        for y in range(20,33):
            for i in range(x+4,x+70,5):p(i,y,'|',D)
    for y in range(2,35):
        line(78,y,'|::|' if y%4 else '|==|',I)
    for y in (2,34):line(77,y,'[====]',K)
    for k in range(3):
        line(5,35+k,('______|___' if k==1 else '__|_______')*15,fade(G,(3-k)/4))
    window(14,5,t);window(125,5,t+6)
    # toy boat, books and shelf
    stamp(43,7,r"""
      |\
      |\\
    /|| \\
   /_||__\\
 \__________/""",J)
    line(49,7,'|>>',P);line(44,11,'\\__________/',T)
    for i,c in enumerate((F,G,T,I,P,R,Q)):
        j=i%3
        for z in range(j,5):p(59+i,7+z,'I' if i%2 else '|',c)
    line(42,12,'[=========================]',I)
    for i in (45,63):line(i,13,'\\|',F)
    # family photo
    box(91,6,16,8,G,'+','=')
    stamp(92,7,['.------------.','|  o     o   |','| /|\\   /|\\  |','|  |  o  |   |','| / \\/|\\/ \\  |',"'------------'"],J)
    p(98,10,'o',O)
    # swinging pendulum
    stamp(110,5,['   ___'," .'   '.",'|   |   |','|   o-- |'," '.___.'",'  |   |','  |   |','  |   |',"  '---'"],I)
    d=round(1.05*sin(pi*t))
    p(114,10,'|',P);p(114+d,11,'|\\/'[d],P);p(114+d,12,'O',N)
    # stack of books on floor
    stamp(11,28,[' .----------.',' (__________]','  [__________)','(____________]',' [____________)'],G)
    line(11,31,'(____________]',T)

def rooms(t,late=False,offset=0,light=0,first=True,travel=1,people=True,sleep1=False,sleep2=False):
    wallpaper(t,late)
    x=43-offset
    if not people:rect(10,28,15,5)
    table(x-17,25,14)
    lamp(x-11,18,light)
    table(135,25,14)
    lamp(142,18,light)
    bed(x,19,33,T)
    bed(84,19,49,G)
    cx=x+19
    dx=round(118-21*travel)
    if people:
        stamp(cx-7,25,["  __       __"," /   '---'   \\"],T)
        stamp(dx-8,25,["   __       __", "  /  '-----'  \\"],I)
        kidface(cx,20,t,late,sleep1)
        dadface(dx,19,t,not late,sleep2)
    quilt(x,19,33,T,N)
    quilt(84,19,49,I,L)
    # small stuffed rabbit
    stamp(x+4,20,[r"(\_/)","(o.o)",'(   )','(")(")'],N)
    if people:
        line(cx-4,26,".'",T)
        line(cx+3,26,"'.",T)
    if first!=1:
        shade(82,0,160,39,.09+.91*first)
    if light>0:
        cast(x-11,21,43,O,.36*light)
        cast(142,21,42,O,.36*light)

def knock(t,start,right,late=False):
    age=t-start
    if age<-.45 or age>2.65:return
    q=max([ramp(age,k-.17,k+.43,.17) for k in (0,.6)])
    side=1 if right else -1
    x=81 if right else 78
    # a raised fist touches the wall
    if -.32<=age<1.19:
        z=round(1*(1-q))
        if right:
            stamp(x+1+z,23,[" __ ", "(__)___","   \\   \\","    \\___\\"],M,True)
        else:
            stamp(x-9-z,23,["     __ ", " ___(__)","/   /", "/___/"],N,True)
        if right:
            line(87+z,26,r"\_____.",J)
        else:
            line(66-z,26,r".___/",T)
    for k in (0,.6):
        u=age-k
        if not 0<=u<=1.95:continue
        cast(x,23,6+u*24,N,1-smooth(u/1.26))
        for i in range(6):
            a=(-1.3+i*.52)
            r=2+u*8
            if u<.95:p(round(x-side*cos(a)*r),round(24+sin(a)*r*.58),'.*+'[i%3],fade(N,1-smooth(u/1.04)))
    if q>.3:
        for xx in range(78,82):
            for yy in range(23,26):col[yy][xx]=mix(I,M,q)

def talkshot(t,late=False):
    for j in range(2,38):
        for x in range(8,157,8):
            if j%5==1:p(x+4*(j%2),j,'+',E)
    for x in (4,153):
        for j in range(3,36):line(x,j,'|:|',G)
    for j in (2,35,36,37):line(4,j,'+'+'-'*150+'+',G if j<=35 else E)
    window(16,6,t)
    table(17,27,19)
    lamp(26,20,1-clamp((t-11)*2))
    # shelf
    stamp(100,4,r"""
              |\
              | \
            /||  \
           /_||___\
         \_________/""",J)
    line(114,4,'|>>',P);line(109,8,'\\_________/',T)
    for i,c in enumerate((F,G,T,I,P,R,Q)):
        j=i%3
        for z in range(j,5):p(125+i,4+z,'I' if i%2 else '|',c)
    line(105,9,'[=============================]',I)
    for i in (108,131):line(i,10,'\\|',F)
    for x in (82,143):
        center(x,13,'(o)',J)
        for j in range(14,35):center(x,j,'|:|',I)
    for j in (14,15,16):line(84,j,('=.'*29) if j==15 else '-'*58,G)
    box(87,17,53,13,G,'/','~')
    # Child. A lock of hair over the left eye, and plaits for the next generation.
    cx=116
    stamp(cx-11,13,r"""
       .--------.
     .'##########'.
    /##############\
   /######/ \#######\
  (###/  /   \#######)
  |##           \####|
  |#              \##|
  (                ##)
 (|                 |)
  |                 |
   \               /
    \             /
     '.         .'
       '-------'""",K if late else M,True)
    ch=U if late else O
    for j in range(13,22):
        for x in range(104,129):
            if grid[j][x]==35:col[j][x]=ch
    if late:
        stamp(99,18,['  .--.',r' {####}=',r'  (##)',r'  (##)',r'   ><',r'   vv'],ch)
        stamp(125,18,['  .--.',r'={####}',r'  (##)',r'  (##)',r'   ><',r'   vv'],ch)
    else:stamp(111,12,['_./',' /'],ch)
    eyes=t%3.8<.19 or t>11.1
    line(109,19,'__     __',ch)
    line(109,20,'--     --' if eyes else 'o      o ',M)
    line(108,21,'    .       ',N)
    line(108,22,'. .     . .',V)
    line(111,23, ' o ' if 5.9<t<7.7 and sin(t*14)>.0 else '---',L)
    stamp(105,26,["  .----'       '----."," /      \\     /      \\","/        '---'        \\"],T)
    for x in (82,143):center(x,34,'|_|',I)
    quilt(81,20,64,T,N)
    # Father sitting at the bedside
    talk=(.5<t<4.8 and not late) or 8.65<t<10
    z=round(.9*sin(t*.71)-.42)
    x=62+z
    stamp(39,20,r"""
                  |          |
              ____|          |___
           .-'    \__________/   '-.
         .'          /   \          '.
        /           /     \           \
       /     .     /       \    .      \
      /      |    '---------''  |       \
     /       |          o       |        \
    /        |                  \         \
   /         |          o        \         '-.___________
  (          |____________________\                       \
  |                                       |   .---------''
   \______________________________________|  /
     |                            |  \______/
     |                            |
     |____________________________|""",J,True)
    # Father gently rests his hand on the quilt.
    stamp(82,29,["  .----------. ",r"-'        \ \ \ ","          | | |"," '--------'-'-'"],M,True)
    stamp(x-15,4,r"""
          .-------------.
       .-'###############'-.
     .'#####################'.
    /#########################\
   /##################/ \######|
  |##################/   \#####|
  |#############/         '###/
  |#########\               #|
   \#####         ___     __ |
    \##.---.                 |
     #(  .                   |
     | \___)                  >
     |                       /
     |                       |
      \                     /
       \                   /
        '---.          _.-'
             '--------'""",L,True)
    for j in range(4,16):
        for i in range(x-15,x+19):
            if grid[j][i]==35:col[j][i]=O if late else I
    if late:stamp(x-4,3,["__./","  /"],O)
    blink=(t+.9)%4.4<.21 or 7.72<t<8.57
    line(x+3,13,'--      --' if blink else ' o      o ',M)
    if not late:
        stamp(x-5,16,r"""
     .--==--==--.
   .'####/~~\####\
  /###'      '###|
  \######/\#####/
   \###########/
    '---------'
""",J,True)
        line(x+2,18,'( )' if talk and sin(t*14)>.0 else '---',M)
    else:line(x+6,18,' o ' if talk and sin(t*14)>.0 else '---',M)
    # Stuffed toy
    stamp(90,20,r"""
 (\     /)
 ( \___/ )
  ( o o )
  (  Y  )
   >---<
  (     )
 (")---(")""",N,True)
    cast(26,22,44,O,.42)
    if t>10.9:
        shade(0,0,160,40,1-.42*smooth((t-10.9)/.75))
# Camera cuts are made on character boundaries. No sprites, textures or
# images go into a frame. All text outside the grid is plain ASCII too.

def compose(t):
    global caption,capbright
    new()
    hits=[]
    pict=1
    if t<4:
        house(t,True,left=.17+.83*smooth((t-1.42)*2),right=.17+.83*smooth((t-.55)*2))
        lettering(t)
        pict=1-smooth((t-3.52)/.48)
    elif t<8.75:
        cemetery(t-4,False)
        pict=ramp(t,4,8.75,.42)
    elif t<16:
        u=t-8.75
        rooms(t,offset=round(11*(1-smooth((u-.8)/2.12))),light=.98,first=smooth((u-3.65)/1.62),people=False)
        pict=ramp(t,8.75,16,.39)
    elif t<28:
        talkshot(t-16)
        pict=ramp(t,16,28,.48)
    elif t<35.5:
        rooms(t,light=0,sleep1=(t<29.56 or t>=33.74),sleep2=t>=33.02)
        hits=[(29.5,True),(32.,False)]
        pict=ramp(t,28,35.5,.58)
    elif t<43:
        u=t-35.5
        v=smooth((u-3.75)/1.6)
        house(u*1.72,left=.20+.72*(1-v)+.72*(ramp(u,6,6.42,.19)+ramp(u,6.6,7.02,.19)),right=.22+.72*(1-v)+.72*(ramp(u,4.35,4.77,.19)+ramp(u,4.95,5.37,.19)))
        pict=ramp(t,35.5,43,.56)
    elif t<48:
        cemetery(t-43,True)
        pict=ramp(t,43,48,.46)
    elif t<61.5:
        talkshot(t-49.5,True)
        pict=ramp(t,48,61.5,.48)
    elif t<84.5:
        move=smooth((t-67.45)/2.9)
        rooms(t,True,travel=move,sleep1=t<77.4 or t>82.62,sleep2=(.01<move<.94 or 73.22<t<74.71 or t>82.0))
        pict=ramp(t,61.5,84.5,.69)
        if t>=72:
            hits=[(77.,True),(80.5,False)]
            if 73.8<t<76.78:
                p(94,24+int((t-73.8)*.96),',',fade(U,ramp(t,73.8,76.78,.44)))
    else:
        u=t-84.5
        house(u,False,left=.18+.77*smooth((u-1.6)*1.25),right=.18+.77*smooth((u-.5)*1.25))
        pict=ramp(t,84.5,92,1.15)
    for s,right in hits:knock(t,s,right,t>=72)
    for start,stop,words in script:
        if start<=t<stop:
            caption=words;capbright=ramp(t,start,stop,.32)
    if pict<1:shade(0,0,W,H,pict)
    return hits

script=[
    (4.38,8.46,'I was eight when we buried my mother.'),
    (9.,12.98,'That night, Father pushed my bed\nup against the wall.'),
    (13.05,15.92,'His bed was on the other side.'),
    (16.27,21.64,'"If you get scared," he said, "knock twice.\nI\'ll knock back."'),
    (21.79,24.34,'"I\'m not scared," I said.'),
    (24.5,27.47,'"Neither am I."'),
    (35.89,39.95,"We did that every night\nuntil I left home."),
    (40.04,42.84,"He always knocked first."),
    (43.43,47.78,"Thirty years later, we buried my father."),
    (48.31,52.46,"That night I tucked my daughter\nunder my old quilt."),
    (52.54,55.02,"I told her about the two knocks."),
    (55.25,57.88,'"I\'m not scared," she said.'),
    (58.,61.,'"Neither am I."'),
    (61.97,65.94,"I lay down on my father's side of the bed."),
    (66.06,71.77,"To reach the wall, I had to roll over\nonto my mother's side."),
    (72.51,75.99,"I wanted my dad."),
    (85.48,91.12,"All those years, I'd thought\nhe was knocking for me.")
]

STORY = r"""
                  T W O   K N O C K S

          .           *                  .
                              .     (       *
       .        .        /\          )
            *           /  \      [==]   .
                .      /    \     |  |      /\
           /\         /      \____|  |     /  \
          /  \       /________________\   /_  _\
         /_  _\       | .--.    .--. |     /  \
          /  \        | |-+| __ |+-| |    /____\
         /____\       | '--'| o|'--' |      ||
      _____||_________|_____|__|_____|______||____


         I was eight when we buried my mother.

            That night, Father pushed my bed
                  up against the wall.
             His bed was on the other side.

      "If you get scared," he said, "knock twice.
                   I'll knock back."

               "I'm not scared," I said.

                    "Neither am I."


               _/          ||       .-----.
   (\_/)     .----.        ||      /#######\    _____
   (o.o)    ( o  o )       ||      ( o   o )   /     \
   (")(")    \_--_/        ||       \=---=/    \_____/
  .------------------.     ||     .--------------------.
  | *  /\  *  /\  *  |     ||     |  .   .   .   .   . |
  |___\/______\/_____|     ||     |____________________|
                           ||
                           ||    knock
                           ||          knock
                           ||
                  knock    ||
            knock          ||
                           ||

       We did that every night until I left home.

                He always knocked first.


                 .                *            .
           .             .              .
                .-----.          .-----.     *
              .'       '.      .'       '.
             |     +     |    |     +     |
             |           |    |           |
             |  MOTHER   |    |  FATHER   |
             |           |    |           |
          ___|___\|/_____|____|___\|/_____|____


        Thirty years later, we buried my father.

            That night I tucked my daughter
                  under my old quilt.
            I told her about the two knocks.

              "I'm not scared," she said.

                    "Neither am I."

       I lay down on my father's side of the bed.

         To reach the wall, I had to roll over
                 onto my mother's side.

                    I wanted my dad.


                           ||          _/
   (\_/)     .----.        ||       .-----.     _____
   (o.o)   @( o  o )@      ||      ( o   o )   /     \
   (")(")  v \_--_/ v      ||       \_---_/    \_____/
  .------------------.     ||     .--------------------.
  | *  /\  *  /\  *  |     ||     |  .   .   .   .   . |
  |___\/______\/_____|     ||     |____________________|
                           ||
                           ||    knock
                           ||          knock
                           ||
                           ||
                  knock    ||
            knock          ||
                           ||


              All those years, I'd thought
                he was knocking for me.


                        *     *

"""


def draw_full(t):
    """Render a 160 by 45 character frame."""
    hits = compose(t)
    for moment, right in hits:
        for i in range(2):
            u = t - moment - .6*i
            if 0 <= u < 1.83:
                x = 81 + (1 if right else -1)*(9 + 12*i)
                center(x, 16-i, 'knock', fade(M, 1-smooth((u-.93)/.9)))
    for i, row in enumerate(caption.splitlines()):
        center(80, 41+i*2, row, fade(N if caption.startswith('"') else M, capbright))


def draw_small(t):
    """An alternative staging for a 56 by 20 character terminal."""
    new()
    lines = STORY.splitlines()
    if t < 4 or 35.5 <= t < 43 or t >= 84.5:
        if t < 4:
            line(0, 0, lines[1], N)
        for i, row in enumerate(lines[3:14]):
            line(0, 2+i, row, I)
            for x, ch in enumerate(row):
                if ch in '.*()':
                    p(x, 2+i, ch, fade(M, .65+.32*sin(t*2+x)))
                if ch == '+':
                    p(x, 2+i, ch, N)
    elif t < 8.75 or 43 <= t < 48:
        for i, row in enumerate(lines[50:59]):
            if t < 8.75 and i >= 2:
                row = ' '*8 + row[:27]
            line(0, 3+i, row, J if i != 6 else M)
    else:
        late = t >= 48
        pos = 79 if late else 30
        slide = round(10*(1-smooth((t-67.45)/2.9))) if 61.5 <= t < 72 else 0
        for i, row in enumerate(lines[pos:pos+7]):
            line(0, 2+i, row[:27], U if late else N)
            if slide and i<4:
                pillow = ("", "    _____", "   /     \\", "   \\_____/")
                line(29, 2+i, pillow[i], I)
                line(32+slide, 2+i, row[32:44], N)
            else:
                line(29, 2+i, row[29:], N if late else J)
        for y in range(1, 15):
            line(27, y, '||', G)
        if (t % 4.5 < .18 or 61.5 <= t < 77.3 or t > 82.4):
            line(14, 4, '-  -', K)
        if (t+.9) % 4.5 < .18 or t > 82:
            line(37+slide, 4, '-   -', K)
        a,b = (77,80.5) if late else (29.5,32)
        for j,s in enumerate([a, a+.6, b, b+.6]):
            u = t-s
            if 0 <= u < 2:
                line([33,39,18,12][j], 10+j, 'knock', fade(M, 1-smooth(u-1)))
                if u < .27:
                    for y in range(3,10):
                        line(27, y, '||', N)
    for a,b,sub in script:
        if a <= t < b:
            for i, row in enumerate(sub.splitlines()):
                center(28, 16+i, row, fade(M, ramp(t,a,b,.32)))


def picture(t, compact=False, color=False):
    """Return rows. Printable content is always 7-bit ASCII."""
    if compact:
        draw_small(t)
        w,h = 56,20
    else:
        draw_full(t)
        w,h = 160,45
    rows = []
    for y in range(h):
        if not color:
            rows.append(''.join(chr(c) for c in grid[y][:w]))
            continue
        chunks = []
        last = None
        for x, ch in enumerate(grid[y][:w]):
            if ch != 32:
                ink = col[y][x]
                if ink != last:
                    chunks.append('\x1b[38;2;%d;%d;%dm' % ink)
                    last = ink
            chunks.append(chr(ch))
        rows.append(''.join(chunks))
    return rows


def play(small, speed, mono):
    cols, rows = shutil.get_terminal_size()
    if cols < 56 or rows < 20:
        print(STORY)
        return
    small = small or cols < 160 or rows < 45
    w, h = (56,20) if small else (160,45)
    x0 = (cols-w)//2 + 1
    y0 = (rows-h)//2 + 1
    control = None
    if os.name == 'nt':
        import ctypes
        kernel = ctypes.windll.kernel32
        handle = kernel.GetStdHandle(-11)
        original = ctypes.c_uint()
        if not (kernel.GetConsoleMode(handle, ctypes.byref(original))
                and kernel.SetConsoleMode(handle, original.value | 4)):
            print(STORY)
            return
        control = (kernel, handle, original.value)
    # Enter the alternate screen and hide the cursor. Put everything back on exit.
    try:
        start = time.monotonic()
        sys.stdout.write('\x1b[?1049h\x1b[?25l\x1b[?7l')
        if not mono:
            sys.stdout.write('\x1b[48;2;6;11;22m')
        sys.stdout.write('\x1b[2J')
        previous = []
        fps = 12
        while True:
            t = (time.monotonic()-start)*speed
            if t >= 92:
                break
            n = int(t*fps)
            new_rows = picture(n/fps, small, not mono)
            update = []
            for i,row in enumerate(new_rows):
                if not previous or previous[i] != row:
                    update.append('\x1b[%d;%dH%s' % (y0+i,x0,row))
            sys.stdout.write(''.join(update))
            sys.stdout.flush()
            previous = new_rows
            time.sleep(max(0, start+(n+1)/(fps*speed)-time.monotonic()))
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write('\x1b[0m\x1b[?7h\x1b[?25h\x1b[?1049l')
        sys.stdout.flush()
        if control is not None:
            kernel, handle, mode = control
            kernel.SetConsoleMode(handle, mode)


def main():
    parser = argparse.ArgumentParser(description='Two Knocks | A silent ASCII story')
    parser.add_argument('--small', action='store_true', help='use the compact 56 x 20 edition')
    parser.add_argument('--mono', action='store_true', help='use your terminal colors')
    parser.add_argument('--text', action='store_true', help='print the illustrated story')
    parser.add_argument('--frame', type=float, help='print a single frame at this time in seconds')
    parser.add_argument('--speed', type=float, default=1.0, help='playback speed, e.g. 1.5')
    args = parser.parse_args()
    if not 0 < args.speed <= 100:
        parser.error('Choose a speed above 0 and at most 100.')
    if args.frame is not None:
        if not 0 <= args.frame < 92:
            parser.error('Choose a time from 0 to just under 92 seconds.')
        print('\n'.join(r.rstrip() for r in picture(args.frame, args.small)))
    elif args.text or not sys.stdout.isatty() or os.environ.get('TERM')=='dumb':
        sys.stdout.write(STORY)
    else:
        play(args.small, args.speed, args.mono or 'NO_COLOR' in os.environ)


if __name__ == '__main__':
    main()
