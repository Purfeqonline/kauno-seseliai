/* Portalas – vieta vietoje: vidinis paveikslėlis piešiamas objekto (lango, ekrano, veidrodžio) keturkampyje su minkštais kraštais.
   gcc -O3 -march=native -ffast-math -shared -fPIC -o /tmp/portalas.so portalas.c -lm */
#include <math.h>
#include <stdint.h>
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static inline float hs(int x,int y,int z){uint32_t h=x*374761393u+y*668265263u+z*2147483647u;h=(h^(h>>13))*1274126177u;return ((h^(h>>16))&0xffff)/65535.f;}
static float vn(float x,float y,int z){int i=floorf(x),j=floorf(y);float u=x-i,v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v);return (hs(i,j,z)*(1-u)+hs(i+1,j,z)*u)*(1-v)+(hs(i,j+1,z)*(1-u)+hs(i+1,j+1,z)*u)*v;}
static float fb(float x,float y,int z){return .5f*vn(x,y,z)+.27f*vn(x*2.1f,y*2.1f,z+1)+.15f*vn(x*4.3f,y*4.3f,z+2)+.08f*vn(x*8.7f,y*8.7f,z+3);}
/* o: ekranas W×H×3; s: vidinis paveikslėlis; iM: ekranas→objekto paveikslėlis (2×3); iQ: ekranas→(u,v) (3×3); R: objekto stačiakampis x0,y0,w,h;
   A: objekto paveikslėlis→vidinis (2×3); par: e, qw, qh (px), feather px, tipas, laikas, mastelis sc, barrel, turinio mastelis, turinio dy, pasukimas, kampų spindulys, al */
void portalas(uint8_t*o,int W,int H,const uint8_t*s,int sw,int sh,const double*iM,const double*iQ,const double*R,const double*A,const double*par,const uint8_t*mk){
  float e=par[0],qw=par[1],qh=par[2],F=par[3];int tp=(int)par[4];float t=par[5],sc=par[6],kb=par[7],cs=par[8],cdy=par[9],rot=par[10],rr=par[11],al0=par[12];int fr=(int)(t*30+.5f);
  float cr=cosf(rot*e),sr=sinf(rot*e),mn=fminf(qw,qh);float shk=tp==2?(hs(fr,7,3)<.12f?1.f:0.f):0;
  #pragma GCC ivdep
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){
    float va,a;double zz=iQ[6]*x+iQ[7]*y+iQ[8];float u=(iQ[0]*x+iQ[1]*y+iQ[2])/zz,v=(iQ[3]*x+iQ[4]*y+iQ[5])/zz;float cu=u-.5f,cv=v-.5f;va=v*qh/qw;
    if(mk){a=mk[y*W+x]/255.f;if(a<=0)continue;}
    else if(tp==4){float d=sqrtf(cu*cu+cv*cv)*2;a=1-ss(1-F/mn*2.2f,1.f,d);if(a<=0)continue;}
    else{float r=rr*mn,dx=fabsf(cu)*qw-(qw*.5f-r),dy=fabsf(cv)*qh-(qh*.5f-r);float d=(dx>0&&dy>0?sqrtf(dx*dx+dy*dy):fmaxf(dx,dy))-r;a=ss(0,F,-d);if(a<=0||zz==0)continue;}
    a*=al0;float d2=cu*cu+cv*cv;
    float bx=cu*(1+kb*e*d2),by=cv*(1+kb*e*d2);
    if(tp==0){float n1=vn(u*5,va*5,11)-.5f,n2=vn(u*5+9,va*5,12)-.5f;bx+=n1*.022f*e;by+=n2*.022f*e*qw/qh;}
    if(tp==2&&e>.05f){float ln=floorf(v*90);bx+=(hs((int)ln,fr/2,5)-.5f)*.006f*e+(shk&&hs((int)(v*14),fr,9)>.6f?.05f*e:0);}
    float ix=iM[0]*x+iM[1]*y+iM[2],iy=iM[3]*x+iM[4]*y+iM[5];float px=R[0]+R[2]*(.5f+bx),py=R[1]+R[3]*(.5f+by);
    px=ix*(1-e)+px*e;py=iy*(1-e)+py*e;float cx=R[0]+R[2]*.5f,cy=R[1]+R[3]*.5f,qx=px-cx,qy=py-cy;float c1=1+(1/cs-1)*e;
    float X=(qx*cr-qy*sr)*c1+cx,Y=(qx*sr+qy*cr)*c1+cy+cdy*e*R[3];
    float c[3]={0,0,0};int nt=(tp==0&&e>.03f)?5:1;float bl=tp==0?e*.012f*R[2]:0;float off=0;
    for(int k=0;k<nt;k++){float ox=nt>1?(k==1)*bl-(k==2)*bl:0,oy=nt>1?(k==3)*bl-(k==4)*bl:0;
      for(int q=0;q<3;q++){float ch=(tp==2||tp==1)?(q-1)*.006f*e*R[2]*(tp==1?1+6*d2:1):0;
        float fx=A[0]*(X+ox+ch)+A[1]*(Y+oy)+A[2]-.5f,fy=A[3]*(X+ox+ch)+A[4]*(Y+oy)+A[5]-.5f;
        if(!q&&!k){float ov=fmaxf(fmaxf(-fx,fx-sw),0)/sw;off=ov;}
        fx=fx<0?-fx:fx>sw-1?2*(sw-1)-fx:fx;fy=fy<0?-fy:fy>sh-1?2*(sh-1)-fy:fy;fx=cl(fx,0,sw-1.001f);fy=cl(fy,0,sh-1.001f);int i=fx,j=fy;float f=fx-i,g=fy-j;if(sc>1.f){f=cl((f-.5f)*sc+.5f,0,1);g=cl((g-.5f)*sc+.5f,0,1);}
        const uint8_t*p=s+(j*sw+i)*3+q;c[q]+=((p[0]*(1-f)+p[3]*f)*(1-g)+(p[sw*3]*(1-f)+p[sw*3+3]*f)*g)/nt;}}
    if(off>0){float k=1-ss(0,.22f,off)*(tp==2?.92f:.45f);for(int q=0;q<3;q++)c[q]*=k;}
    uint8_t*O=o+(y*W+x)*3;
    if(tp==0){ /* stiklas: šerkšnas kampuose, atspindžiai, vėsus rūkas */
      float ew=fminf(fminf(u,1-u),fminf(v,1-v)*qh/qw),fz=ss(.20f,-.10f,ew+(fb(u*7,va*7,21)-.5f)*.42f)*.8f;float cry=.55f+.75f*fb(u*30,va*30,31);float w=u*.8f+va*.42f-t*.10f;w-=floorf(w/1.3f)*1.3f;float st=ss(.035f,0,fabsf(w-.52f)-.05f)*.8f+ss(.012f,0,fabsf(w-.68f)-.012f)*.55f;
      const float hz[3]={150,128,108},wh[3]={250,238,224};for(int q=0;q<3;q++){c[q]=c[q]*(1-.20f*e)+hz[q]*.20f*e;c[q]=c[q]*(1-.16f*e)+O[q]*.16f*e;c[q]+=st*e*30;c[q]=c[q]*(1-fz*e*.86f)+wh[q]*cry*.80f*fz*e*.86f;}
    }else if(tp==1){float vg=1-ss(.10f,.27f,d2)*.95f*e;float hl=ss(.05f,0,sqrtf((cu+.17f)*(cu+.17f)+(cv+.19f)*(cv+.19f))-.05f)*e;for(int q=0;q<3;q++){c[q]=c[q]*vg*(1-.15f*e)+hl*105;}c[2]+=ss(.16f,.24f,d2)*(1-ss(.24f,.27f,d2))*70*e;
    }else if(tp==2||tp==5){ /* kineskopas */
      float Yl=.114f*c[0]+.587f*c[1]+.299f*c[2];const float t5[3]={.80f,1.12f,.86f},t2[3]={1.22f,1.03f,.90f};const float*tn=par[13]>0?t5:t2;float ds=(par[13]>0?.80f:.45f)*e;
      float lp=qh/84.f,sl=lp>1.6f?(.5f+.5f*cosf(6.2831853f*v*84))*ss(1.6f,3.2f,lp):0;float bar=fabsf(v-fmodf(t*.55f+.2f,1.25f));bar=ss(.10f,0,bar);float ns=(hs((int)(u*qw/3),(int)(v*qh/3),fr)-.5f)*46*e;float vg=1-(ss(.13f,.50f,d2)*.85f)*e;float gl=ss(.30f,0,fabsf(u*.9f+v*.5f-.42f))*ss(.62f,.1f,v)*e*16;
      float pul=1+.05f*e*(hs(fr,1,1)-.5f)*2;for(int q=0;q<3;q++){c[q]=(c[q]*(1-ds)+Yl*tn[q]*ds)*(1+.34f*e)*pul;c[q]*=1-.40f*sl*e;c[q]=c[q]*(1+.22f*bar*e)+ns+7*e;c[q]=c[q]*vg+gl;}
    }else if(tp==3){float dk=ss(0,.16f,fminf(fminf(u,1-u)*qw,fminf(v,1-v)*qh)/mn);float w=u+v*.35f;float st=ss(.05f,0,fabsf(w-.40f)-.05f);const float tn[3]={1.10f,1.0f,.90f};for(int q=0;q<3;q++){c[q]=c[q]*(1-e*(.22f+.45f*(1-dk)))*(1+(tn[q]-1)*e)+st*e*26+8*e;}
    }
    for(int q=0;q<3;q++)O[q]=(uint8_t)(cl(O[q]*(1-a)+c[q]*a,0,255)+.5f);
  }
}
