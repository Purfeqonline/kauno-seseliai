// Paprastas trikampių piešėjas su gylio buferiu (perspektyva arba lygiagreti projekcija). gcc -O3 -march=native -ffast-math -shared -fPIC ras.c -o ras.so -lm
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct{float x,y,z,u,v,wx,wy,wz;} V;
static float hs(int x,int y,int s){unsigned h=x*374761393u+y*668265263u+s*2147483647u*3u; h=(h^(h>>13))*1274126177u; return ((h^(h>>16))&0xffffff)/16777216.f;}
static float vn(float x,float y,int s){int i=floorf(x),j=floorf(y);float a=x-i,b=y-j;a=a*a*(3-2*a);b=b*b*(3-2*b);return (hs(i,j,s)*(1-a)+hs(i+1,j,s)*a)*(1-b)+(hs(i,j+1,s)*(1-a)+hs(i+1,j+1,s)*a)*b;}
static float fb(float x,float y,int s){return vn(x,y,s)*.55f+vn(x*2.1f,y*2.1f,s+1)*.3f+vn(x*4.3f,y*4.3f,s+2)*.15f;}
// cam: ex,ey,ez, rt[3], up[3], fw[3], f, ortho(0/1), W,H, ox,oy
static const float *LM;static int LW,LH;static float LX,LY,LS;
static float lampa(float x,float y){float a=(x-LX)/LS,b=(y-LY)/LS;int i=a,j=b;if(!LM||a<0||b<0||i>=LW-1||j>=LH-1)return 0;a-=i;b-=j;return (LM[j*LW+i]*(1-a)+LM[j*LW+i+1]*a)*(1-b)+(LM[(j+1)*LW+i]*(1-a)+LM[(j+1)*LW+i+1]*a)*b;}
static int spalva(int ty,const float*c,float u,float v,float wx,float wy,float wz,const float*n,int seed,int day,float*o){
  float r=c[0],g=c[1],b=c[2],em=0,e0=1.f,e1=.72f,e2=.34f;
  if(ty==7){ float d=u*u+v*v; float t=fb(u*3.2f+seed*7,v*3.2f,seed)*.75f+fb(u*9+seed,v*9,seed+5)*.45f; if(v<-.55f){ if(fabsf(u)>.05f) return 0; r*=.45f;g*=.42f;b*=.4f;} else { if(d>1||t<.30f+.42f*d) return 0; float k=.62f+.55f*fb(u*7,v*7,seed+9)+.18f*v; r*=k;g*=k;b*=k; } }
  if(ty==8){ if(fabsf(v)>1) return 0; }
  if(ty==1||ty==2||ty==3){ // 1 namas, 2 bažnyčia su aukštais langais, 3 mūras be langų
    if(ty==1){ float pu=u/3.1f,pv=v/3.2f; int iu=floorf(pu),iv=floorf(pv); float a=pu-iu,d=pv-iv; if(a>.32f&&a<.68f&&d>.28f&&d<.80f&&v>.3f){ float h=hs(iu+seed*13,iv,seed); if(h<.40f){em=.85f+.3f*hs(iu,iv,seed+3); if(fabsf(a-.5f)<.03f) em*=.5f;} else {r*=.22f;g*=.24f;b*=.30f;} } else if(a>.27f&&a<.73f&&d>.22f&&d<.86f){r*=1.12f;g*=1.12f;b*=1.12f;} }
    if(ty==2){ float P=c[3],hb=c[4],ht=c[5],w=c[6]; float a=u/P-floorf(u/P)-.5f; a*=P; float top=ht-(a*a)/(w)*2.2f; if(v>hb&&v<top&&fabsf(a)<w){ float h=hs((int)floorf(u/P),seed,3); if(h<c[7]) em=.6f; else {r*=.20f;g*=.22f;b*=.28f;} if(fabsf(a)<.12f) {em*=.4f;} } else if(v>hb-.5f&&v<top+.7f&&fabsf(a)<w+.5f){r*=1.15f;g*=1.15f;b*=1.15f;} if(fabsf(fabsf(a)-P*.5f)<.45f){r*=.86f;g*=.86f;b*=.86f;} }
    float k=.90f+.2f*fb(u*1.3f,v*1.3f,seed); r*=k;g*=k;b*=k; }
  if(ty==4){ float x=wx/16,y=wy/9; float q=fb(x,y,11); float q2=fb(x*2.7f,y*2.7f,17); if(q>.60f||(q>.52f&&q2>.58f)){r=.62f;g=.68f;b=.78f;} else {float k=.8f+.5f*fb(wx/5,wy/2,5); r*=k;g*=k;b*=k;} }
  if(ty==5){ float k=.92f+.14f*fb(wx/9,wy/9,3); r*=k;g*=k;b*=k; }
  if(ty==9){ float k=fb(wx/4.2f,wy/2.2f+wz*.5f,seed+21); float m=(k-c[3]+.09f)/.18f; m=m<0?0:m>1?1:m; r=r*(1-m)+.70f*m; g=g*(1-m)+.76f*m; b=b*(1-m)+.86f*m; }
  if(ty==6){ o[0]=r;o[1]=g;o[2]=b; return 2; }
  float ld=n[0]*-.45f+n[1]*-.55f+n[2]*.70f; if(ld<0)ld=0; float sk=.5f+.5f*n[2]; float L=day?1.f:0; float A=day?.55f:.30f, M=day?.60f:.62f;
  float lr=A*(.72f+.25f*sk)+M*ld*.86f, lg=A*(.86f+.25f*sk)+M*ld*.93f, lb=A*(1.12f+.3f*sk)+M*ld*1.06f; float la=day?0:lampa(wx,wy)*expf(-fmaxf(0,wz)/9.f);
  o[0]=r*(lr+la*1.25f); o[1]=g*(lg+la*.86f); o[2]=b*(lb+la*.42f);
  if(em>0&&!day){o[0]=e0*em;o[1]=e1*em;o[2]=e2*em;} else if(em>0){o[0]=.30f;o[1]=.30f;o[2]=.34f;} (void)L; return 1; }
void piesti(int nt,const float*P,const float*UV,const float*C,const int*T,const int*S,const float*cam,float*img,float*zb,int day,float fog,const float*lm,int lw,int lh,float lx,float ly,float ls){
  LM=lm;LW=lw;LH=lh;LX=lx;LY=ly;LS=ls; int W=cam[14],H=cam[15]; float f=cam[12]; int ort=cam[13]>.5f; for(int i=0;i<W*H;i++)zb[i]=1e9f;
  for(int t=0;t<nt;t++){ const float*p=P+t*9; float e1[3]={p[3]-p[0],p[4]-p[1],p[5]-p[2]},e2[3]={p[6]-p[0],p[7]-p[1],p[8]-p[2]}; float n[3]={e1[1]*e2[2]-e1[2]*e2[1],e1[2]*e2[0]-e1[0]*e2[2],e1[0]*e2[1]-e1[1]*e2[0]}; float L=sqrtf(n[0]*n[0]+n[1]*n[1]+n[2]*n[2]); if(L<1e-9f)continue; n[0]/=L;n[1]/=L;n[2]/=L;
    float vd=ort?(n[0]*cam[9]+n[1]*cam[10]+n[2]*cam[11]):(n[0]*(p[0]-cam[0])+n[1]*(p[1]-cam[1])+n[2]*(p[2]-cam[2])); if(vd>0){n[0]=-n[0];n[1]=-n[1];n[2]=-n[2];} if(T[t]==7||T[t]==8){n[0]=0;n[1]=-.5f;n[2]=.8f;}
    V a[4],q[8]; int m=0; for(int i=0;i<3;i++){float d[3]={p[i*3]-cam[0],p[i*3+1]-cam[1],p[i*3+2]-cam[2]}; a[i].x=d[0]*cam[3]+d[1]*cam[4]+d[2]*cam[5]; a[i].y=d[0]*cam[6]+d[1]*cam[7]+d[2]*cam[8]; a[i].z=d[0]*cam[9]+d[1]*cam[10]+d[2]*cam[11]; a[i].u=UV[t*6+i*2];a[i].v=UV[t*6+i*2+1];a[i].wx=p[i*3];a[i].wy=p[i*3+1];a[i].wz=p[i*3+2];}
    float zn=ort?-1e8f:4.f; for(int i=0;i<3;i++){V A=a[i],B=a[(i+1)%3]; int ia=A.z>zn,ib=B.z>zn; if(ia)q[m++]=A; if(ia!=ib){float k=(zn-A.z)/(B.z-A.z); float*fa=(float*)&A,*fb_=(float*)&B; V c;float*fc=(float*)&c; for(int j=0;j<8;j++)fc[j]=fa[j]+(fb_[j]-fa[j])*k; q[m++]=c;}} if(m<3)continue;
    float sx[8],sy[8],iz[8]; for(int i=0;i<m;i++){ if(ort){sx[i]=cam[16]+f*q[i].x;sy[i]=cam[17]-f*q[i].y;iz[i]=1;} else {iz[i]=1/q[i].z;sx[i]=cam[16]+f*q[i].x*iz[i];sy[i]=cam[17]-f*q[i].y*iz[i];} }
    for(int k=1;k+1<m;k++){ int I[3]={0,k,k+1}; float x0=sx[0],y0=sy[0],x1=sx[k],y1=sy[k],x2=sx[k+1],y2=sy[k+1]; float D=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0); if(fabsf(D)<1e-6f)continue; int X0=fmaxf(0,floorf(fminf(x0,fminf(x1,x2)))),X1=fminf(W-1,ceilf(fmaxf(x0,fmaxf(x1,x2)))),Y0=fmaxf(0,floorf(fminf(y0,fminf(y1,y2)))),Y1=fminf(H-1,ceilf(fmaxf(y0,fmaxf(y1,y2))));
      for(int y=Y0;y<=Y1;y++)for(int x=X0;x<=X1;x++){ float px=x+.5f,py=y+.5f; float w1=((px-x0)*(y2-y0)-(x2-x0)*(py-y0))/D,w2=((x1-x0)*(py-y0)-(px-x0)*(y1-y0))/D,w0=1-w1-w2; if(w0<0||w1<0||w2<0)continue; float w[3]={w0*iz[I[0]],w1*iz[I[1]],w2*iz[I[2]]}; float s=1/(w[0]+w[1]+w[2]); float z=ort?(w0*q[I[0]].z+w1*q[I[1]].z+w2*q[I[2]].z):s; if(z>=zb[y*W+x])continue;
        #define Q(m_) ((w[0]*q[I[0]].m_+w[1]*q[I[1]].m_+w[2]*q[I[2]].m_)*s)
        float o[3]; float wx=Q(wx),wy=Q(wy),wz=Q(wz); int r=spalva(T[t],C+t*8,Q(u),Q(v),wx,wy,wz,n,S[t],day,o); if(!r)continue; zb[y*W+x]=z; float g=(ort||fog<=0)?0:1-expf(-z/fog); if(r==2)g*=.4f; float fc[3]={.20f,.27f,.37f}; float*d=img+(y*W+x)*3; for(int j=0;j<3;j++)d[j]=o[j]*(1-g)+fc[j]*g; } } } }
