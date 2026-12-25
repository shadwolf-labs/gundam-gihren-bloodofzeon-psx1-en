import struct
def cmp0(b,o):
    n=struct.unpack_from('<I',b,o+8)[0]; p=o+12; out=bytearray()
    while len(out)<n:
        z=b[p]; p+=1; out+=bytes(z)
        if len(out)>=n: break
        l=b[p]; p+=1; out+=b[p:p+l]; p+=l
    return bytes(out[:n]),p
def mrg(b,o=0):
    size,n=struct.unpack_from('<II',b,o+4); offs=list(struct.unpack_from('<%dI'%n,b,o+12)); 
    offs2=offs+[size]
    return [(o+a) for a in offs],o+size
