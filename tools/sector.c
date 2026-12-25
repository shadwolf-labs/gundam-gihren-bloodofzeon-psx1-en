/* EDC + ECC of Mode 2 Form 1 sectors, same as cdsector.fix_form1: fix(buf, count) */
#include <string.h>
typedef unsigned char u8; typedef unsigned int u32;
static u32 E[256]; static u8 F[256], B[256]; static int ok;
static void init(void){ for(int i=0;i<256;i++){ u32 e=i; for(int k=0;k<8;k++) e=(e>>1)^((e&1)?0xD8018001u:0); E[i]=e; int j=(i<<1)^((i&0x80)?0x11D:0); F[i]=j; B[i^F[i]]=i; } ok=1; }
static void blk(u8*s,int ma,int mi,int mm,int inc,int d){ int size=ma*mi; for(int m=0;m<ma;m++){ int x=(m>>1)*mm+(m&1); u8 a=0,b=0; for(int k=0;k<mi;k++){ u8 t=s[12+x]; x+=inc; if(x>=size) x-=size; a^=t; b^=t; a=F[a]; } a=B[F[a]^b]; s[d+m]=a; s[d+m+ma]=a^b; } }
__declspec(dllexport) void fix(u8*p,int n){ if(!ok) init(); for(;n--;p+=2352){ u32 e=0; for(int i=16;i<2072;i++) e=(e>>8)^E[(e^p[i])&255]; memcpy(p+2072,&e,4); u8 h[4]; memcpy(h,p+12,4); memset(p+12,0,4); blk(p,86,24,2,86,2076); blk(p,52,43,86,88,2248); memcpy(p+12,h,4);} }
