// SD0 packing of the game's files (see tools/sd0.py). Built into work/sd0.dll with gcc -O2 -shared.
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#define X __declspec(dllexport)
X int sd0_unpack(const uint8_t*s,int sn,uint8_t*o,int left){          // -> bytes read, or <0
  const uint8_t*b=s,*e=s+sn;uint8_t*o0=o,*oe=o+left;
  for(;;){ if(b>=e)return -1; int f=*b++,t=8;
    while(f){ if(f&1){ int a=*b++,c=*b++,n=a&15;
        if(n==2){n=(c<<4|a>>4)+18; if(b+n>e||o+n>oe)return -2; memcpy(o,b,n);o+=n;b+=n;left-=n;}
        else if(n==1){n=(a>>4)+3; if(o+n>oe)return -3; memset(o,c,n);o+=n;left-=n;}
        else { int d=c<<4|a>>4; if(!n)n=*b+++16; if(!d||o-d<o0||o+n>oe)return -4; left-=n; while(n--){*o=o[-d];o++;} } }
      else { if(o>=oe)return -5; *o++=*b++; left--; }
      f>>=1;t--; }
    if(t<left){ left-=t; while(t-->0)*o++=*b++; }
    else { while(left-->0)*o++=*b++; return b-s; } } }
X int sd0_pack(const uint8_t*d,int n,uint8_t*out){                    // optimal parse, -> packed length
  int *cost=malloc((n+1)*4),*ml=malloc((n+1)*4),*md=malloc((n+1)*4),*tk=malloc((n+1)*4);
  int *head=malloc(65536*4),*prev=malloc((n+1)*4); memset(head,255,65536*4);
  for(int i=0;i<n;i++){ int bl=0,bd=0; if(i+2<n){ int h=(d[i]*2654435u^d[i+1]*40503u^d[i+2]*257u)&65535; int m=n-i; if(m>271)m=271;
      for(int j=head[h];j>=0&&i-j<=4095;j=prev[j]){ if(bl&&d[j+bl]!=d[i+bl])continue; int k=0; while(k<m&&d[j+k]==d[i+k])k++; if(k>bl){bl=k;bd=i-j;if(k==m)break;} }
      prev[i]=head[h];head[h]=i; } ml[i]=bl;md[i]=bd; }
  // raw runs: q = min over j of cost[j]+8j with j>=i+18 and j<=i+18+4095 -> monotone deque
  int *dq=malloc((n+1)*4),a=0,z=0; cost[n]=0;
  for(int i=n-1;i>=0;i--){ int c=cost[i+1]+9,t=1<<16; 
    int r=1; while(r<18&&i+r<n&&d[i+r]==d[i])r++;
    for(int k=3;k<=r;k++) if(cost[i+k]+17<c){c=cost[i+k]+17;t=2<<16|k;}
    for(int k=3;k<=ml[i]&&k<16;k++) if(cost[i+k]+17<c){c=cost[i+k]+17;t=3<<16|k;}
    for(int k=16;k<=ml[i];k++) if(cost[i+k]+25<c){c=cost[i+k]+25;t=3<<16|k;}
    int j=i+18; if(j<=n){ while(z>a&&cost[dq[z-1]]+8LL*dq[z-1]>=cost[j]+8LL*j)z--; dq[z++]=j; }
    while(z>a&&dq[a]>i+18+4095)a++;
    if(z>a){ int k=dq[a]-i; if(cost[i+k]+17+8*k<c){c=cost[i+k]+17+8*k;t=4<<16|k;} }
    cost[i]=c;tk[i]=t; }
  int o=0,fp=-1,bit=8,i=0;
  while(i<n){ if(bit==8){fp=o++;out[fp]=0;bit=0;} int t=tk[i]>>16,k=tk[i]&65535;
    if(t==1)out[o++]=d[i++];
    else { out[fp]|=1<<bit;
      if(t==2){out[o++]=(k-3)<<4|1;out[o++]=d[i];}
      else if(t==3){int q=md[i];int lo=k<16?k:0;out[o++]=(q&15)<<4|lo;out[o++]=q>>4;if(k>=16)out[o++]=k-16;}
      else {int q=k-18;out[o++]=(q&15)<<4|2;out[o++]=q>>4;memcpy(out+o,d+i,k);o+=k;}
      i+=k; }
    bit++; }
  if(bit==8||!n){ /* decoder stops by itself when nothing is left */ }
  free(cost);free(ml);free(md);free(tk);free(head);free(prev);free(dq); return o; }
// ---- sd0_repack: new contents, but the original's packed groups (flag byte + 8 pieces) are kept byte for byte wherever they still
// unpack to the right bytes; only the gaps between them are packed anew, each with a multiple of 8 pieces. (Small release patches.)
typedef struct{int so,se,o,e,np,last;}Grp;                            // stream from/to, output from/to
static int enc(const uint8_t*d,int s,int E,int last,const int*ml,const int*md,uint8_t*out){   // pack d[s..E) -> bytes, -1 = not possible
  int n=E-s; if(!n)return 0; const int INF=1<<29; int *c=malloc((n+1)*32),*t=malloc((n+1)*32),*dq=malloc((n+1)*32),a[8]={0},z[8]={0};
  for(int r=0;r<8;r++)c[n*8+r]=(!r||last)?0:INF;
  for(int i=n-1;i>=0;i--){ int run=1; while(run<18&&i+run<n&&d[s+i+run]==d[s+i])run++; int m=ml[s+i]; if(m>n-i)m=n-i;
    for(int r=0;r<8;r++){ int q=(r+7)&7,b=c[(i+1)*8+q]+9,w=1<<16|1;
      #define T(k,cc,ty) {int v=c[(i+(k))*8+q]+(cc); if(v<b){b=v;w=(ty)<<16|(k);}}
      for(int k=3;k<=run;k++)T(k,17,2)
      for(int k=3;k<=m&&k<16;k++)T(k,17,3)
      for(int k=m;k>=16&&k>m-12;k--)T(k,25,3)
      int *D=dq+q*(n+1); int j=i+18;
      if(j<=n){ if(c[j*8+q]<INF){ while(z[q]>a[q]&&c[D[z[q]-1]*8+q]+8LL*D[z[q]-1]>=c[j*8+q]+8LL*j)z[q]--; D[z[q]++]=j; } }
      while(z[q]>a[q]&&D[a[q]]>i+18+4095)a[q]++;
      if(z[q]>a[q]){ int k=D[a[q]]-i; T(k,17+8*k,4) }
      if(b>INF)b=INF; c[i*8+r]=b;t[i*8+r]=w; } }
  int r=0; if(last)for(int k=1;k<8;k++)if(c[k]<c[r])r=k;
  if(c[r]>=INF){free(c);free(t);free(dq);return -1;}
  int o=0,fp=-1,bit=8,i=0;
  while(i<n){ if(bit==8){fp=o++;out[fp]=0;bit=0;} int w=t[i*8+r]>>16,k=t[i*8+r]&65535; const uint8_t*p=d+s+i;
    if(w==1)out[o++]=*p; else { out[fp]|=1<<bit;
      if(w==2){out[o++]=(k-3)<<4|1;out[o++]=*p;}
      else if(w==3){int q=md[s+i];out[o++]=(q&15)<<4|(k<16?k:0);out[o++]=q>>4;if(k>=16)out[o++]=k-16;}
      else {int q=k-18;out[o++]=(q&15)<<4|2;out[o++]=q>>4;memcpy(out+o,p,k);o+=k;} }
    i+=k;bit++;r=(r+7)&7; }
  free(c);free(t);free(dq);return o; }
static int fits(const Grp*q,const uint8_t*s,const uint8_t*u,const uint8_t*d,int n,int a){
  int L=q->e-q->o; if(L<8||a+L>n||(q->last?a+L!=n:q->np!=8)||memcmp(u+q->o,d+a,L))return 0;
  int P=q->so,f=s[P++],w=a; for(int k=0;k<q->np;k++,f>>=1){ if(!(f&1)){P++;w++;continue;} int b=s[P],c=s[P+1],m=b&15; P+=2;
    if(m==2){m=(c<<4|b>>4)+18;P+=m;} else if(m==1)m=(b>>4)+3; else { int D=c<<4|b>>4; if(!m)m=s[P++]+16; if(w<D)return 0; for(int j=0;j<m;j++)if(d[w+j]!=d[w+j-D])return 0; } w+=m; }
  return 1; }
X int sd0_repack(const uint8_t*s,int sn,const uint8_t*u,int un,const uint8_t*d,int n,uint8_t*out,int*kept){
  Grp*g=malloc((un+2)*sizeof(Grp)); int ng=0,p=0,o=0;                 // the original's groups
  while(o<un){ Grp*q=g+ng++; q->so=p;q->o=o; int f=s[p++],k=0; for(;k<8&&o<un;k++,f>>=1){ if(!(f&1)){p++;o++;continue;}
      int a=s[p],c=s[p+1],m=a&15; p+=2; if(m==2){m=(c<<4|a>>4)+18;p+=m;} else if(m==1)m=(a>>4)+3; else if(!m)m=s[p++]+16; o+=m; }
    q->se=p;q->e=o;q->np=k;q->last=o>=un; }
  // walk through the new file; a group fits at x if all its pieces unpack to the right bytes there. After a gap: the longest row of groups
  int *h=malloc(65536*4),*pv=malloc((ng+1)*4); memset(h,255,65536*4);
  #define H(x) (int)((*(const uint64_t*)(x)*0x9E3779B97F4A7C15ull)>>48)
  for(int i=ng-1;i>=0;i--)if(g[i].e-g[i].o>=8){int k=H(u+g[i].o);pv[i]=h[k];h[k]=i;}
  Grp**use=malloc((n/8+2)*sizeof*use); int*at=malloc((n/8+2)*4),nu=0,x=0,nx=0;
  while(x+8<=n){ int best=-1,bl=0;
    if(nx<ng&&fits(g+nx,s,u,d,n,x))best=nx;
    else { int tries=0; for(int j=h[H(d+x)];j>=0&&tries<200;j=pv[j]){ if(memcmp(u+g[j].o,d+x,8))continue; tries++;
        int w=x,c=0,k=j; while(k<ng&&c<64&&fits(g+k,s,u,d,n,w)){w+=g[k].e-g[k].o;k++;c++;} if(c>=3&&w-x>bl||c&&w==n){bl=w-x;best=j;} } }
    if(best<0){x++;continue;}
    use[nu]=g+best;at[nu++]=x;x+=g[best].e-g[best].o;nx=best+1; }
  int *ml=calloc(n+1,4),*md=calloc(n+1,4),*hd=malloc(65536*4),*pr=malloc((n+1)*4); memset(hd,255,65536*4); int ui=0;      // matches, only needed in the gaps
  for(int i=0;i<n;i++){ while(ui<nu&&at[ui]+use[ui]->e-use[ui]->o<=i)ui++; int in=ui<nu&&i>=at[ui]&&i<at[ui]+use[ui]->e-use[ui]->o; 
    if(i+2<n){ int k0=(d[i]*2654435u^d[i+1]*40503u^d[i+2]*257u)&65535; 
      { int m=n-i,bl=0,bd=0; if(m>271)m=271; for(int j=in?-1:hd[k0];j>=0&&i-j<=4095;j=pr[j]){ if(bl&&d[j+bl]!=d[i+bl])continue; int k=0; while(k<m&&d[j+k]==d[i+k])k++; if(k>bl){bl=k;bd=i-j;if(k==m)break;} } ml[i]=bl;md[i]=bd; }
      pr[i]=hd[k0];hd[k0]=i; } }
  int w=0,pos=0,keep=0; 
  for(int i=0;i<=nu;i++){ int to=i<nu?at[i]:n; int r=enc(d,pos,to,i==nu,ml,md,out+w);
    if(r<0)continue;                                                  // no way to end on a full group: pack this group anew as well
    w+=r; if(i<nu){int L=use[i]->se-use[i]->so;memcpy(out+w,s+use[i]->so,L);w+=L;keep+=L;pos=at[i]+use[i]->e-use[i]->o; if(use[i]->last)break;} else pos=n; }
  *kept=keep; free(g);free(h);free(pv);free(use);free(at);free(ml);free(md);free(hd);free(pr); return pos==n?w:-1; }
