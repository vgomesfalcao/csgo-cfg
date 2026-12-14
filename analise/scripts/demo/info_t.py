import glob,os,datetime
R=r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\replays"
def var(b,i):
    s=v=0
    while True:
        c=b[i]; i+=1; v|=(c&127)<<s; s+=7
        if c<128: return v,i
for f in sorted(glob.glob(R+r"\*.info")):
    b=open(f,"rb").read(); i=0; d={}
    while i<len(b):
        k,i=var(b,i); w=k&7; n=k>>3
        if w==0: v,i=var(b,i)
        elif w==1: v=int.from_bytes(b[i:i+8],"little"); i+=8
        elif w==2:
            l,i=var(b,i); v=None; i+=l
        elif w==5: v=int.from_bytes(b[i:i+4],"little"); i+=4
        else: break
        if v is not None and n not in d: d[n]=v
    print(os.path.basename(f)[9:30], datetime.datetime.fromtimestamp(d[2]).strftime("%d/%m/%Y %H:%M:%S") if 2 in d else d, "dem" if os.path.exists(f[:-5]) else "SEM DEM")
