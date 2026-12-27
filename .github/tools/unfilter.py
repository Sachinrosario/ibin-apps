# Undo the call-instruction filter Inno Setup applies to .exe and .dll data (Inno 5.2+ variant).
import sys,hashlib
def dec(buf,flip=True):
    b=bytearray(buf); n=len(b); i=0
    while i<n:
        x=b[i]; i+=1
        if x not in (0xe8,0xe9): continue
        if 0x10000-((i-1)%0x10000) <5: continue
        if i+4>n: break
        if b[i+3] in (0,0xff):
            off=(i+4)&0xffffff
            rel=(b[i]|b[i+1]<<8|b[i+2]<<16)
            rel=(rel-off)&0xffffffff
            b[i]=rel&0xff;b[i+1]=(rel>>8)&0xff;b[i+2]=(rel>>16)&0xff
            if flip and rel&0x800000: b[i+3]=(~b[i+3])&0xff
        i+=4
    return bytes(b)
