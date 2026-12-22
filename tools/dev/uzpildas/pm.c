// Vietos užpildymas iš tos pačios scenos gabalėlių (PatchMatch + balsavimas, keliomis raiškomis).
// gcc -O3 -march=native -ffast-math -shared -fPIC -o /tmp/pm.so pm.c -lm
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <float.h>
static unsigned long long rs=88172645463325252ULL; static inline unsigned rn(){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return (unsigned)(rs>>11);}
static inline float dist(const float*I,const float*C,int W,int H,int x,int y,int u,int v,int r,float best){
  float s=0,w=0; for(int j=-r;j<=r;j++){ int yy=y+j,vv=v+j; if(yy<0||yy>=H)continue;
    for(int i=-r;i<=r;i++){ int xx=x+i; if(xx<0||xx>=W)continue; const float*a=I+3*(yy*W+xx),*b=I+3*(vv*W+u+i); float c=C[yy*W+xx]; float d0=a[0]-b[0],d1=a[1]-b[1],d2=a[2]-b[2]; s+=c*(d0*d0+d1*d1+d2*d2); w+=c; }
    if(s>best*(2*r+1)*(2*r+1)*1.02f) return 1e30f; }
  return w>0?s/w:1e30f; }
// I: HxWx3 float (vieta jau užpildyta pradiniu spėjimu), M: 1 = pildoma, S: 1 = galima imti gabalėlio centrą, it – kartojimai, last – paskutinė raiška (kopijuoti, ne vidurkinti)
void seed(unsigned long long s){rs=s;}
void fill(float*I,const unsigned char*M,const unsigned char*S,int W,int H,int r,int it,int last,int*NX,int*NY,int init,float lam){
  int n=W*H; float*C=malloc(n*4),*D=malloc(n*4),*O=malloc(n*12); int*sx=malloc(n*4),*sy=malloc(n*4),ns=0; unsigned char*ok=calloc(n,1),*T=calloc(n,1);
  for(int y=r;y<H-r;y++)for(int x=r;x<W-r;x++){ if(!S[y*W+x])continue; int g=1; for(int j=-r;j<=r&&g;j++)for(int i=-r;i<=r;i++)if(M[(y+j)*W+x+i]){g=0;break;} if(g){ok[y*W+x]=1;sx[ns]=x;sy[ns++]=y;} }
  if(!ns)return;
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){int g=0;for(int j=-r;j<=r&&!g;j++)for(int i=-r;i<=r;i++){int yy=y+j,xx=x+i;if(yy>=0&&yy<H&&xx>=0&&xx<W&&M[yy*W+xx]){g=1;break;}}T[y*W+x]=g;}
  int*dd=malloc(n*4); for(int i=0;i<n;i++)dd[i]=M[i]?9999:0; for(int k=0;k<2;k++){ for(int y=0;y<H;y++)for(int x=0;x<W;x++){int p=y*W+x; if(x&&dd[p-1]+1<dd[p])dd[p]=dd[p-1]+1; if(y&&dd[p-W]+1<dd[p])dd[p]=dd[p-W]+1;} for(int y=H-1;y>=0;y--)for(int x=W-1;x>=0;x--){int p=y*W+x; if(x<W-1&&dd[p+1]+1<dd[p])dd[p]=dd[p+1]+1; if(y<H-1&&dd[p+W]+1<dd[p])dd[p]=dd[p+W]+1;} }
  for(int i=0;i<n;i++)C[i]=powf(1.25f,-dd[i])+.02f;
  for(int i=0;i<n;i++)if(T[i]){ int u=NX[i],v=NY[i]; if(!init||u<r||v<r||u>=W-r||v>=H-r||!ok[v*W+u]){int q=rn()%ns;NX[i]=sx[q];NY[i]=sy[q];} }
  #define EX(u,v) (lam*sqrtf((float)((u-x)*(u-x)+(v-y)*(v-y))))
  for(int t=0;t<it;t++){
    for(int i=0;i<n;i++)if(T[i]){int x=i%W,y=i/W;D[i]=dist(I,C,W,H,x,y,NX[i],NY[i],r,1e30f)+EX(NX[i],NY[i]);}
    for(int k=0;k<5;k++){ int d=k&1?-1:1; for(int q=0;q<n;q++){ int i=d>0?q:n-1-q; if(!T[i])continue; int x=i%W,y=i/W;
        #define TRY(U,V) {int u=U,v=V; if(u>=r&&v>=r&&u<W-r&&v<H-r&&ok[v*W+u]){float e=EX(u,v); if(e<D[i]){float z=dist(I,C,W,H,x,y,u,v,r,D[i]-e)+e; if(z<D[i]){D[i]=z;NX[i]=u;NY[i]=v;}}}}
        if(x-d>=0&&x-d<W&&T[i-d])TRY(NX[i-d]+d,NY[i-d]) if(y-d>=0&&y-d<H&&T[i-d*W])TRY(NX[i-d*W],NY[i-d*W]+d)
        for(int a=W>H?W:H;a>=1;a/=2)TRY(NX[i]+(int)(rn()%(2*a+1))-a,NY[i]+(int)(rn()%(2*a+1))-a)
        for(int a=0;a<3;a++){int z=rn()%ns;TRY(sx[z],sy[z])} } }
    int cp=last&&t==it-1; memcpy(O,I,n*12);
    double mean=0;int m=0; for(int i=0;i<n;i++)if(T[i]){mean+=D[i];m++;} mean/=m; float s2=mean*.6f+1;
    for(int i=0;i<n;i++)if(M[i]){ int x=i%W,y=i/W; float a[3]={0,0,0},w=0,bw=-1; int bu=0,bv=0;
      for(int j=-r;j<=r;j++)for(int k=-r;k<=r;k++){int xx=x+k,yy=y+j; if(xx<0||yy<0||xx>=W||yy>=H)continue; int p=yy*W+xx; if(!T[p])continue; int u=NX[p]-k,v=NY[p]-j; const float*c=I+3*(v*W+u); float z=C[p]*expf(-D[p]/(2*s2))+1e-9f; if(cp)z*=expf(-(k*k+j*j)/2.f); a[0]+=z*c[0];a[1]+=z*c[1];a[2]+=z*c[2];w+=z; }
      a[0]/=w;a[1]/=w;a[2]/=w;
      if(cp){ // tikras taškas iš šaltinio, artimiausias balsavimo vidurkiui
        for(int j=-r;j<=r;j++)for(int k=-r;k<=r;k++){int xx=x+k,yy=y+j; if(xx<0||yy<0||xx>=W||yy>=H)continue; int p=yy*W+xx; if(!T[p])continue; int u=NX[p]-k,v=NY[p]-j; const float*c=I+3*(v*W+u); float e=(c[0]-a[0])*(c[0]-a[0])+(c[1]-a[1])*(c[1]-a[1])+(c[2]-a[2])*(c[2]-a[2])+(k*k+j*j)*4.f; if(bw<0||e<bw){bw=e;bu=u;bv=v;}}
        const float*c=I+3*(bv*W+bu); O[3*i]=c[0];O[3*i+1]=c[1];O[3*i+2]=c[2]; }
      else {O[3*i]=a[0];O[3*i+1]=a[1];O[3*i+2]=a[2];} }
    memcpy(I,O,n*12);
  }
  free(C);free(D);free(O);free(sx);free(sy);free(ok);free(T);free(dd);
}
