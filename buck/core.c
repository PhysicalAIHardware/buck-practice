// Two-layer router, layout extraction, switching simulator, thermal solver. All lengths mm, SI otherwise.
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define G 0.25
#define MX 200
#define MY 150
#define NC (MX*MY)
#define CLR 0.2
#define EXTRA 0.05
#define VR 0.3      /* via pad radius */
#define VD 0.3      /* via drill */
#define WMIN 0.25
#define DMAX 1.8f
typedef struct {double x,y,w,h; int net;} Pad;
typedef struct {double x0,y0,x1,y1,w; int layer,net;} Seg;
typedef struct {double x,y; int net;} Via;
typedef struct {int nx,ny,np,ns,nv; Pad p[64]; Seg s[2000]; Via v[200]; double W,H; float d[2][NC]; float vd[NC];} Ctx;

static double rectd(double x,double y,const Pad*p){double a=fabs(x-p->x)-p->w/2,b=fabs(y-p->y)-p->h/2;a=a>0?a:0;b=b>0?b:0;return sqrt(a*a+b*b);}
static double segd(double x,double y,const Seg*s){double dx=s->x1-s->x0,dy=s->y1-s->y0,l=dx*dx+dy*dy,t=l>0?((x-s->x0)*dx+(y-s->y0)*dy)/l:0;t=t<0?0:t>1?1:t;double a=x-s->x0-t*dx,b=y-s->y0-t*dy;return sqrt(a*a+b*b)-s->w/2;}
#define BOX(x0,x1,y0,y1) int i0=(int)((x0-DMAX)/G),i1=(int)((x1+DMAX)/G)+1,j0=(int)((y0-DMAX)/G),j1=(int)((y1+DMAX)/G)+1;if(i0<0)i0=0;if(j0<0)j0=0;if(i1>=c->nx)i1=c->nx-1;if(j1>=c->ny)j1=c->ny-1;for(int i=i0;i<=i1;i++)for(int j=j0;j<=j1;j++)
// clearance to every shape of another net, per layer; vd = distance limits that apply to vias of any net (hole spacing, no via in pad)
static void field(Ctx*c,int net){
  for(int i=0;i<c->nx;i++)for(int j=0;j<c->ny;j++){double x=i*G,y=j*G,e=fmin(fmin(x,c->W-x),fmin(y,c->H-y))-0.32;float f=e<DMAX?e:DMAX;c->d[0][i*MY+j]=c->d[1][i*MY+j]=f;c->vd[i*MY+j]=DMAX;}
  for(int k=0;k<c->np;k++){Pad*p=c->p+k;BOX(p->x-p->w/2,p->x+p->w/2,p->y-p->h/2,p->y+p->h/2){float d=rectd(i*G,j*G,p);int q=i*MY+j;if(p->net!=net){if(d<c->d[0][q])c->d[0][q]=d;}else if(d<c->vd[q])c->vd[q]=d;}}
  for(int k=0;k<c->ns;k++){Seg*s=c->s+k;if(s->net==net)continue;BOX(fmin(s->x0,s->x1)-s->w/2,fmax(s->x0,s->x1)+s->w/2,fmin(s->y0,s->y1)-s->w/2,fmax(s->y0,s->y1)+s->w/2){float d=segd(i*G,j*G,s);int q=i*MY+j;if(d<c->d[s->layer][q])c->d[s->layer][q]=d;}}
  for(int k=0;k<c->nv;k++){Via*v=c->v+k;BOX(v->x-VR,v->x+VR,v->y-VR,v->y+VR){float r=hypot(i*G-v->x,j*G-v->y);int q=i*MY+j;if(v->net!=net){float d=r-VR;if(d<c->d[0][q])c->d[0][q]=d;if(d<c->d[1][q])c->d[1][q]=d;}float hh=r-0.4;if(hh<c->vd[q])c->vd[q]=hh;}}
}
static float dist[2*NC];static int from[2*NC];static unsigned char tgt[2*NC];
#pragma clang diagnostic ignored "-Wunused-function"
typedef struct{float k;int n;}HN;static HN hp[16*NC];static int hn;
static void push(float k,int n){int i=hn++;while(i){int p=(i-1)/2;if(hp[p].k<=k)break;hp[i]=hp[p];i=p;}hp[i].k=k;hp[i].n=n;}
static HN pop(void){HN r=hp[0],l=hp[--hn];int i=0;for(;;){int c=2*i+1;if(c>=hn)break;if(c+1<hn&&hp[c+1].k<hp[c].k)c++;if(l.k<=hp[c].k)break;hp[i]=hp[c];i=c;}hp[i]=l;return r;}
static float wid(Ctx*c,int l,int q,double wm){float w=2*(c->d[l][q]-CLR-EXTRA);return w>wm?wm:w;}
static int viaok(Ctx*c,int q){return c->d[0][q]>=VR+CLR+.02&&c->d[1][q]>=VR+CLR+.02&&c->vd[q]>=VR+.02;}
// sources are cells with dist==0 already pushed; viagoal: stop at first legal via cell (ground fan-out)
static int search(Ctx*c,double wm,double viac,int viagoal,int toponly){
  static const int di[8]={1,-1,0,0,1,1,-1,-1},dj[8]={0,0,1,-1,1,-1,1,-1};
  while(hn){HN a=pop();int n=a.n;if(a.k>dist[n])continue;int l=n/NC,q=n%NC,i=q/MY,j=q%MY;
    if(tgt[n])return n; if(viagoal&&l==0&&viaok(c,q))return n;
    float w=wid(c,l,q,wm);
    for(int k=0;k<8;k++){int a1=i+di[k],b=j+dj[k];if(a1<0||b<0||a1>=c->nx||b>=c->ny)continue;int q2=a1*MY+b;float w2=wid(c,l,q2,wm);if(w2<WMIN)continue;float m=w<w2?w:w2;if(m<WMIN)m=WMIN;
      float nd=a.k+(k<4?1:1.41421f)*G*(0.4f+0.6f*(float)(wm/m))*(l?1.6f:1.f);int n2=l*NC+q2;if(nd<dist[n2]){dist[n2]=nd;from[n2]=n;push(nd,n2);}}
    if(!toponly&&viac>0&&viaok(c,q)){int n2=(1-l)*NC+q;float nd=a.k+viac;if(nd<dist[n2]){dist[n2]=nd;from[n2]=n;push(nd,n2);}}
  }return -1;}
static void reset(void){for(int i=0;i<2*NC;i++){dist[i]=1e9;from[i]=-1;}memset(tgt,0,sizeof tgt);hn=0;}
static void src(int n){if(dist[n]>0){dist[n]=0;from[n]=-1;push(0,n);}}
static void padcells(Ctx*c,Pad*p,void(*f)(int)){for(int i=(int)ceil((p->x-p->w/2+.05)/G);i*G<=p->x+p->w/2-.05;i++)for(int j=(int)ceil((p->y-p->h/2+.05)/G);j*G<=p->y+p->h/2-.05;j++)if(i>=0&&j>=0&&i<c->nx&&j<c->ny)f(i*MY+j);}
static void settgt(int n){tgt[n]=1;}
static int emit(Ctx*c,int n,int net,double wm){ // write the path as merged segments
  while(from[n]>=0){int m=from[n];if(c->ns>1990||c->nv>190)return -1;
    if(n/NC!=m/NC){int q=n%NC;c->v[c->nv++]=(Via){(q/MY)*G,(q%MY)*G,net};n=m;continue;}
    int l=n/NC,q=n%NC,r=m%NC;float w=fminf(wid(c,l,q,wm),wid(c,l,r,wm));if(w<WMIN)w=WMIN;w=floorf(w*10+1e-3f)/10;if(w<WMIN)w=WMIN;
    c->s[c->ns++]=(Seg){(q/MY)*G,(q%MY)*G,(r/MY)*G,(r%MY)*G,w,l,net};n=m;}return 0;}
static int route_net(Ctx*c,int net,double wm,double viac){
  int id[64],n=0,done[64]={0};for(int k=0;k<c->np;k++)if(c->p[k].net==net)id[n++]=k;if(n<2)return 0;done[0]=1;int fail=0,s0=c->ns,v0=c->nv;field(c,net);
  for(int it=1;it<n;it++){reset();for(int k=0;k<n;k++)padcells(c,c->p+id[k],done[k]==1?src:settgt);
    for(int k=0;k<n;k++)if(done[k]==2){/* unreachable pad */}
    for(int k=s0;k<c->ns;k++){Seg*s=c->s+k;src(s->layer*NC+(int)lround(s->x0/G)*MY+(int)lround(s->y0/G));src(s->layer*NC+(int)lround(s->x1/G)*MY+(int)lround(s->y1/G));}
    for(int k=v0;k<c->nv;k++){int q=(int)lround(c->v[k].x/G)*MY+(int)lround(c->v[k].y/G);src(q);src(NC+q);}
    int e=search(c,wm,viac,0,0);if(e<0){for(int k=0;k<n;k++)if(!done[k])fail++;return fail;}
    int ei=(e%NC)/MY,ej=(e%NC)%MY;for(int k=0;k<n;k++)if(!done[k]&&rectd(ei*G,ej*G,c->p+id[k])<=0){done[k]=1;break;}
    if(emit(c,e,net,wm)<0)return n; if(c->nv>v0)field(c,net);}
  return 0;}
static int fan_ground(Ctx*c,int net,const int*nvia){int fail=0;for(int k=0;k<c->np;k++)if(c->p[k].net==net)for(int m=0;m<nvia[k];m++){field(c,net);reset();padcells(c,c->p+k,src);int e=search(c,1.5,0,1,1);if(e<0||dist[e]>8){if(!m)fail++;break;}int q=e%NC;emit(c,e,net,1.5);c->v[c->nv++]=(Via){(q/MY)*G,(q%MY)*G,net};}return fail;}
static Ctx C;static int comp[NC],stk[NC];
// bottom ground plane: label connected copper; returns number of ground vias outside the main piece
static int plane(Ctx*c,int gnd){field(c,gnd);for(int q=0;q<NC;q++)comp[q]=0;int lab=0,best=0,bn=0;
  for(int i=0;i<c->nx;i++)for(int j=0;j<c->ny;j++){int q=i*MY+j;if(comp[q]||c->d[1][q]<CLR+.13)continue;lab++;int sp=0,n=0;stk[sp++]=q;comp[q]=lab;while(sp){int a=stk[--sp];n++;int I=a/MY,J=a%MY;int nb[4][2]={{I+1,J},{I-1,J},{I,J+1},{I,J-1}};for(int k=0;k<4;k++){int x=nb[k][0],y=nb[k][1];if(x<0||y<0||x>=c->nx||y>=c->ny)continue;int b=x*MY+y;if(!comp[b]&&c->d[1][b]>=CLR+.13){comp[b]=lab;stk[sp++]=b;}}}if(n>bn){bn=n;best=lab;}}
  int bad=0;for(int k=0;k<c->nv;k++)if(c->v[k].net==gnd){int q=(int)lround(c->v[k].x/G)*MY+(int)lround(c->v[k].y/G);if(comp[q]!=best)bad++;}
  for(int q=0;q<NC;q++)comp[q]=comp[q]==best;return bad;}
// returns number of unconnected pads; segs out: x0 y0 x1 y1 w layer net ; vias out: x y net
int route(double W,double H,int np,const double*pads,const int*nvia,int nnet,int gnd,const int*order,const double*wm,const double*viac,int nfix,const double*fix,int tries,
          int*ns,double*segs,int*nv,double*vias,int*planebad,unsigned char*mask){
  Ctx*c=&C;int ord[16];memcpy(ord,order,nnet*sizeof(int));int bestf=999;static Ctx B;
  for(int t=0;t<tries;t++){c->W=W;c->H=H;c->nx=(int)(W/G)+1;c->ny=(int)(H/G)+1;c->np=np;c->ns=c->nv=0;for(int k=0;k<np;k++)c->p[k]=(Pad){pads[5*k],pads[5*k+1],pads[5*k+2],pads[5*k+3],(int)pads[5*k+4]};
    for(int k=0;k<nfix;k++)c->v[c->nv++]=(Via){fix[2*k],fix[2*k+1],gnd};
    int f=0,first=-1;for(int k=0;k<nnet;k++){int n=ord[k],r=n==gnd?fan_ground(c,n,nvia):route_net(c,n,wm[n],viac[n]);if(r&&first<0)first=k;f+=r;}
    int pb=plane(c,gnd);f+=pb;if(f<bestf){bestf=f;B=*c;*planebad=pb;}if(!f)break;if(first>0){int n=ord[first];memmove(ord+1,ord,first*sizeof(int));ord[0]=n;}else if(first<0){/* plane cut: ground last next time does not help */break;}else break;}
  *c=B;plane(c,gnd);for(int i=0;i<c->nx;i++)for(int j=0;j<c->ny;j++)mask[i*c->ny+j]=comp[i*MY+j];
  *ns=c->ns;*nv=c->nv;for(int k=0;k<c->ns;k++){Seg*s=c->s+k;double*o=segs+7*k;o[0]=s->x0;o[1]=s->y0;o[2]=s->x1;o[3]=s->y1;o[4]=s->w;o[5]=s->layer;o[6]=s->net;}
  for(int k=0;k<c->nv;k++){vias[3*k]=c->v[k].x;vias[3*k+1]=c->v[k].y;vias[3*k+2]=c->v[k].net;}return bestf;}

// ---------- switching simulator: nodal analysis, trapezoidal rule with backward Euler after each event ----------
#define MN 48
#ifndef HF2
#define HF1 0.5e-9   /* edge step while settling */
#define HF2 0.1e-9   /* edge step in the last three periods */
#endif
static int lu(int n,double*a,int*p){for(int k=0;k<n;k++){int m=k;for(int i=k+1;i<n;i++)if(fabs(a[i*MN+k])>fabs(a[m*MN+k]))m=i;p[k]=m;if(m!=k)for(int j=0;j<n;j++){double t=a[k*MN+j];a[k*MN+j]=a[m*MN+j];a[m*MN+j]=t;}double d=a[k*MN+k];if(fabs(d)<1e-15)return -1;for(int i=k+1;i<n;i++){double f=a[i*MN+k]/=d;if(f)for(int j=k+1;j<n;j++)a[i*MN+j]-=f*a[k*MN+j];}}return 0;}
static void lus(int n,const double*a,const int*p,double*b){for(int k=0;k<n;k++){double t=b[k];b[k]=b[p[k]];b[p[k]]=t;}for(int i=0;i<n;i++)for(int j=0;j<i;j++)b[i]-=a[i*MN+j]*b[j];for(int i=n-1;i>=0;i--){for(int j=i+1;j<n;j++)b[i]-=a[i*MN+j]*b[j];b[i]/=a[i*MN+i];}}
// RL branches (a,b,R,L,emf,i0), capacitors (a,b,C,v0), one switch (a,b), one diode (a,b). Node 0 is ground.
// out waveforms for the last period: t, v[probes]. loss: per RL branch, switch, diode (average W)
#define ML 96
int sim(int nn,int nl,const int*la,const double*lp,const double*Lm,int ncap,const int*ca,const double*cp,const int*sw,double ron,double tr,const int*dd,double vf,double rd,
        double T,double vin,double duty,double vref,int nref,int kl,double il0,double lind,double cout,int periods,int npr,const int*pr,int maxo,int*no,double*out,double*loss,double*dutyout){
  int n=nn-1;static double A[MN*MN],LUc[4][MN*MN];int pc[4][MN],hv[4];double v[MN]={0},b[MN],iL[128],vL[128]={0},iC[64]={0},vC[64];if(n>MN-2||nl>ML||ncap>60)return -2;static double Gm[4][ML*ML];static double gkey[4];static int gnext;for(int i=0;i<4;i++)gkey[i]=-1;gnext=0;
  for(int k=0;k<nl;k++)iL[k]=lp[4*k+3];for(int k=0;k<ncap;k++)vC[k]=cp[2*k+1];
  // a capacitor with one end on ground fixes the initial node voltage
  for(int k=0;k<ncap;k++){if(!ca[2*k+1]&&ca[2*k])v[ca[2*k]]=vC[k];}
  int don=1;*no=0;for(int k=0;k<nl+2;k++)loss[k]=0;double gs0=1e-7,gsw=gs0;memset(hv,0,sizeof hv);double iint=il0,dint=duty,ia=0;
  double fine=80e-9;
  for(int per=0;per<periods;per++){int last=per==periods-1;double hf=per<periods-3?HF1:HF2,hc=8e-9;if(per==periods-3)memset(hv,0,sizeof hv);ia=0;double t=0,avg=0,ton=duty*T;int be=2;
    while(t<T-1e-13){int edge=(t<fine)||(t>=ton-1e-13&&t<ton+fine);double h=edge?hf:hc,next=t<fine-1e-13?fine:t<ton-1e-13?ton:t<ton+fine-1e-13?ton+fine:T;if(t+h>next-1e-13)h=next-t;
      double t1=t+h,x;if(t1<=ton+1e-13)x=t1/tr;else x=1-(t1-ton)/tr;x=x<0?0:x>1?1:x;double g1=x<=0?gs0:x>=1?1/ron:gs0+x*x*x/ron;int gch=g1!=gsw;gsw=g1;
      if((fabs(t)<1e-13||fabs(t-ton)<1e-13))be=2;int useBE=be>0;
      for(int tryd=0;tryd<3;tryd++){int slot=(h==hc&&!useBE)?(don?0:1):(h==hf&&!useBE&&(x<=0||x>=1))?-2:-1;(void)gch;
        int key=1+(x>=1?1:0);double*M=A;int*pp;static int ptmp[MN];pp=ptmp;int need=1;if(slot>=0){int s=slot;M=LUc[s];pp=pc[s];need=hv[s]!=key;hv[s]=key;}
        else if(slot==-2){int s=2+(don?0:1);M=LUc[s];pp=pc[s];need=hv[s]!=key;hv[s]=key;}
        double cC=useBE?1/h:2/h;double*g=0; // branch conductance matrix (R + c L)^-1 with all magnetic coupling, cached per step size
        for(int i=0;i<4;i++)if(fabs(gkey[i]-cC)<1e-6*cC)g=Gm[i];
        if(!g){int s_=gnext;gnext=(gnext+1)%4;gkey[s_]=cC;g=Gm[s_];static double Q[ML*ML];for(int i=0;i<nl;i++)for(int j=0;j<=i;j++)Q[i*ML+j]=Lm[i*nl+j]*cC+(i==j?lp[4*i]:0);
          for(int i=0;i<nl;i++)for(int j=0;j<=i;j++){double z=Q[i*ML+j];for(int k=0;k<j;k++)z-=Q[i*ML+k]*Q[j*ML+k];if(i==j){if(z<=0)return -5;Q[i*ML+i]=sqrt(z);}else Q[i*ML+j]=z/Q[j*ML+j];}
          static double Qi[ML*ML];memset(Qi,0,sizeof Qi);for(int j=0;j<nl;j++){Qi[j*ML+j]=1/Q[j*ML+j];for(int i=j+1;i<nl;i++){double z=0;for(int k=j;k<i;k++)z-=Q[i*ML+k]*Qi[k*ML+j];Qi[i*ML+j]=z/Q[i*ML+i];}}
          for(int i=0;i<nl;i++)for(int j=0;j<=i;j++){double z=0;for(int k=i;k<nl;k++)z+=Qi[k*ML+i]*Qi[k*ML+j];g[i*ML+j]=g[j*ML+i]=z;}}
        #define ST(a,bb,g) {int i_=(a)-1,j_=(bb)-1;if(i_>=0)M[i_*MN+i_]+=g;if(j_>=0)M[j_*MN+j_]+=g;if(i_>=0&&j_>=0){M[i_*MN+j_]-=g;M[j_*MN+i_]-=g;}}
        if(need){memset(M,0,sizeof(double)*MN*MN);for(int i=0;i<n;i++)M[i*MN+i]=1e-9;for(int k=0;k<nl;k++){int a=la[2*k]-1,c_=la[2*k+1]-1;for(int m=0;m<nl;m++){double y=g[k*ML+m];int e=la[2*m]-1,f=la[2*m+1]-1;if(a>=0&&e>=0)M[a*MN+e]+=y;if(a>=0&&f>=0)M[a*MN+f]-=y;if(c_>=0&&e>=0)M[c_*MN+e]-=y;if(c_>=0&&f>=0)M[c_*MN+f]+=y;}}for(int k=0;k<ncap;k++)ST(ca[2*k],ca[2*k+1],cp[2*k]*cC);ST(sw[0],sw[1],gsw);ST(dd[0],dd[1],don?1/rd:1e-9);if(lu(n,M,pp))return -3;}
        memset(b,0,sizeof b);
        #define CUR(a,bb,i) {if(a)b[(a)-1]-=(i);if(bb)b[(bb)-1]+=(i);}
        double Ie[ML],Ic[64],rh[ML];for(int k=0;k<nl;k++){double z=0;for(int m=0;m<nl;m++)z+=Lm[k*nl+m]*iL[m];double E=lp[4*k+2];rh[k]=E+cC*z+(useBE?0:vL[k]+E-lp[4*k]*iL[k]);}
        for(int k=0;k<nl;k++){double z=0;for(int m=0;m<nl;m++)z+=g[k*ML+m]*rh[m];Ie[k]=z;CUR(la[2*k],la[2*k+1],Ie[k]);}
        for(int k=0;k<ncap;k++){double gc=cp[2*k]*cC;Ic[k]=useBE?-gc*vC[k]:-gc*vC[k]-iC[k];CUR(ca[2*k],ca[2*k+1],Ic[k]);}
        if(don)CUR(dd[0],dd[1],-vf/rd);
        lus(n,M,pp,b);double vd=(dd[0]?b[dd[0]-1]:0)-(dd[1]?b[dd[1]-1]:0);int nd=vd>vf;if(nd!=don&&tryd<2){don=nd;continue;}
        #define V(a) ((a)?b[(a)-1]:0)
        double uu[ML];for(int k=0;k<nl;k++)uu[k]=V(la[2*k])-V(la[2*k+1]);for(int k=0;k<nl;k++){double in=Ie[k];for(int m=0;m<nl;m++)in+=g[k*ML+m]*uu[m];if(last)loss[k]+=h*lp[4*k]*in*in;iL[k]=in;vL[k]=uu[k];}
        for(int k=0;k<ncap;k++){double u=V(ca[2*k])-V(ca[2*k+1]);iC[k]=cp[2*k]*cC*u+Ic[k];vC[k]=u;}
        if(last){double u=V(sw[0])-V(sw[1]);loss[nl]+=h*u*u*gsw;double id=don?(vd-vf)/rd:0;loss[nl+1]+=h*id*vd;}
        for(int i=0;i<n;i++)v[i+1]=b[i];break;}
      if(be)be--;t=t1;avg+=h*v[nref];ia+=h*iL[kl];if(last&&*no<maxo){double*o=out+(*no)*(npr+1);o[0]=t;for(int k=0;k<npr;k++)o[k+1]=v[pr[k]];(*no)++;}}
    avg/=T;if(!(fabs(avg)<1e3))return -4;ia/=T;{ // cascaded current and voltage loops: only a way to reach the steady state, not a model of a real controller
      double e=vref-avg;iint+=.01*cout/T*e;double ei=iint+.12*cout/T*e-ia,g=lind/(T*vin);dint+=.05*g*ei;duty=dint+.35*g*ei;if(duty<.05)duty=.05;if(duty>.95)duty=.95;}}
  for(int k=0;k<nl+2;k++)loss[k]/=T;*dutyout=duty;return 0;}

// ---------- heat: two copper sheets joined through the board, 1 mm cells, banded Cholesky ----------
int heat(int nx,int ny,const double*kt,const double*kb,const double*gz,const double*q,double h,double*T){ // kt,kb sheet conductance W/K per square; gz W/K per cell
  int n=2*nx*ny,bw=2*ny;double*A=calloc((size_t)n*(bw+1),sizeof(double));double a=h*1e-6;
  #define ID(l,i,j) (2*((i)*ny+(j))+(l))
  #define AT(r,c_) A[(size_t)(r)*(bw+1)+(c_)-(r)+bw]
  for(int l=0;l<2;l++){const double*k=l?kb:kt;for(int i=0;i<nx;i++)for(int j=0;j<ny;j++){int r=ID(l,i,j);AT(r,r)+=a;T[r]=l?0:q[i*ny+j];
    if(i){double g=2*k[i*ny+j]*k[(i-1)*ny+j]/(k[i*ny+j]+k[(i-1)*ny+j]);int s=ID(l,i-1,j);AT(r,r)+=g;AT(s,s)+=g;AT(r,s)-=g;}
    if(j){double g=2*k[i*ny+j]*k[i*ny+j-1]/(k[i*ny+j]+k[i*ny+j-1]);int s=ID(l,i,j-1);AT(r,r)+=g;AT(s,s)+=g;AT(r,s)-=g;}}}
  for(int i=0;i<nx*ny;i++){AT(2*i,2*i)+=gz[i];AT(2*i+1,2*i+1)+=gz[i];AT(2*i+1,2*i)-=gz[i];}
  for(int r=0;r<n;r++){int c0=r-bw<0?0:r-bw;for(int c_=c0;c_<=r;c_++){int k0=c_-bw>c0?c_-bw:c0;double s=AT(r,c_);const double*x=&AT(r,k0),*y=&AT(c_,k0);double z=0;
    {
    #pragma clang fp reassociate(on)
    for(int k=0;k<c_-k0;k++)z+=x[k]*y[k];}
    s-=z;if(c_==r){if(s<=0){free(A);return -1;}AT(r,r)=sqrt(s);}else AT(r,c_)=s/AT(c_,c_);}}
  for(int r=0;r<n;r++){int c0=r-bw<0?0:r-bw;double s=T[r];for(int c_=c0;c_<r;c_++)s-=AT(r,c_)*T[c_];T[r]=s/AT(r,r);}
  for(int r=n-1;r>=0;r--){T[r]/=AT(r,r);int c0=r-bw<0?0:r-bw;for(int c_=c0;c_<r;c_++)T[c_]-=AT(r,c_)*T[r];}
  free(A);return 0;}
