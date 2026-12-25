import sys,re
# bigscan.py BIN LBA SIZE : SJIS density in one big file of a MODE2/2352 image (streamed)
p,lba,size=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); f=open(p,'rb')
pat=re.compile(rb'(?:[\x81-\x9f\xe0-\xef][\x40-\x7e\x80-\xfc]|[\x20-\x7e]){8,}'); k2=re.compile(rb'[\x82\x83][\x40-\xfc]')
tot=0; samp=[]; n=(size+2047)//2048; i=0; chunk=4096
while i<n:
    c=min(chunk,n-i); f.seek((lba+i)*2352); raw=f.read(2352*c)
    d=b''.join(raw[j*2352+24:j*2352+2072] for j in range(c)); i+=c
    for m in pat.finditer(d):
        k=len(k2.findall(m.group()))
        if k>=5:
            tot+=k
            if len(samp)<10 and k>=10: samp.append(m.group()[:60].decode('cp932','replace'))
print('kana-ish',tot); print(' | '.join(samp))
