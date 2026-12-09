#!/usr/bin/env python3
"""Disegna l'icona dell'applicazione come PNG, senza librerie esterne.

Serve per l'installazione come app: il manifesto e l'icona di iPhone e iPad vogliono dei PNG veri,
e il file dell'applicazione dev'essere uno solo, quindi le icone ci finiscono dentro come data URL.
Un quadrato blu con sopra una gru a torre bianca a traliccio (coordinate su 100, scalate al lato).
"""
import zlib, struct, base64

BLU=(52,38,242); BIANCO=(255,255,255); TENUE=(201,196,253)

def poli(*p): return [(p[i],p[i+1],p[i+2],p[i+3]) for i in range(0,len(p)-2,2)]
# (colore, spessore, segmenti) oppure (colore, None, rettangolo x,y,w,h,raggio); disegnati in ordine
GRU=[(TENUE,2,poli(22,28,40,15,80,28)),
     (BIANCO,3.5,[(36,82,36,22),(44,82,44,22)]),
     (BIANCO,2,poli(36,80,44,72,36,64,44,56,36,48,44,40,36,32,44,24)),
     (BIANCO,3,[(44,27,81,27),(44,34,78,34),(20,27,36,27),(20,34,36,34)]),
     (BIANCO,2,poli(47,34,52,27,57,34,62,27,67,34,72,27,77,34)),
     (BIANCO,5,[(28,82,52,82)]),
     (BIANCO,2,[(70,34,70,56)]),
     (TENUE,None,(19,36,10,8,2))]

def distSegmento(x,y,x1,y1,x2,y2):
    dx,dy=x2-x1,y2-y1; l=dx*dx+dy*dy
    t=0 if l==0 else max(0,min(1,((x-x1)*dx+(y-y1)*dy)/l))
    return ((x-x1-t*dx)**2+(y-y1-t*dy)**2)**0.5

def disegna(lato):
    s=lato/100
    px=[[list(BLU) for _ in range(lato)] for _ in range(lato)]
    def stendi(col,bordo,sdf):
        # sdf in unità da 100: copertura con mezzo pixel di sfumatura per bordi lisci
        x0,y0,x1,y1=(max(0,int(v*s)+d) for v,d in zip(bordo,(-2,-2,2,2)))
        for y in range(y0,min(lato,y1)):
            for x in range(x0,min(lato,x1)):
                c=max(0.0,min(1.0,0.5-sdf((x+0.5)/s,(y+0.5)/s)*s))
                if c: px[y][x]=[p+(q-p)*c for p,q in zip(px[y][x],col)]
    for col,w,forma in GRU:
        if w is None:
            rx,ry,rw,rh,r=forma
            def sdf(x,y):
                qx=abs(x-rx-rw/2)-rw/2+r; qy=abs(y-ry-rh/2)-rh/2+r
                return (max(qx,0)**2+max(qy,0)**2)**0.5+min(max(qx,qy),0)-r
            stendi(col,(rx,ry,rx+rw,ry+rh),sdf)
        else:
            for x1,y1,x2,y2 in forma:
                stendi(col,(min(x1,x2)-w,min(y1,y2)-w,max(x1,x2)+w,max(y1,y2)+w),
                       lambda x,y:distSegmento(x,y,x1,y1,x2,y2)-w/2)
    # gancio: arco di cerchio sotto la fune
    stendi(BIANCO,(60,54,76,68),lambda x,y:gancio(x,y))
    return [[tuple(round(v) for v in p) for p in r] for r in px]

def gancio(x,y):
    import math
    d=distSegmento(x,y,70,56,70,59)
    a=math.atan2(y-63,x-70)  # cerchio di raggio 4 centrato in (70,63), dall'alto in giro fino a sinistra
    if -math.pi/2<=a or a<=-math.pi*0.95: d=min(d,abs(((x-70)**2+(y-63)**2)**0.5-4))
    return d-1.3

def png(px):
    lato=len(px)
    grezzo=b''.join(b'\x00'+b''.join(struct.pack('3B',*p) for p in riga) for riga in px)
    def pezzo(tipo,dati):
        c=tipo+dati
        return struct.pack('>I',len(dati))+c+struct.pack('>I',zlib.crc32(c)&0xffffffff)
    return (b'\x89PNG\r\n\x1a\n'
            +pezzo(b'IHDR',struct.pack('>IIBBBBB',lato,lato,8,2,0,0,0))
            +pezzo(b'IDAT',zlib.compress(grezzo,9))
            +pezzo(b'IEND',b''))

def dataUrl(lato):
    return 'data:image/png;base64,'+base64.b64encode(png(disegna(lato))).decode()

if __name__=='__main__':
    import sys
    open(sys.argv[1] if len(sys.argv)>1 else 'icona.png','wb').write(png(disegna(512)))
    print('scritta icona 512×512')
