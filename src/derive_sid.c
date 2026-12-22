/* userenv.dll 缺少的函式。scripts/patch_wine.py 內嵌編譯後的機器碼。
   clang --target=x86_64-pc-windows-msvc -ffreestanding -fno-builtin -Os -mno-sse -mno-stack-arg-probe -fno-asynchronous-unwind-tables -w -c derive_sid.c
   lld-link /nodefaultlib /dll /entry:_DllMainCRTStartup /merge:.rdata=.text /out:s.dll derive_sid.obj

   DeriveAppContainerSidFromAppContainerName: S-1-15-2-<first 7 dwords of SHA256(lowercase UTF-16 name)> */
typedef unsigned U; typedef unsigned short W; typedef unsigned char C; typedef unsigned long long Q;
__declspec(dllexport) const volatile int rel[2]={0x11111111,0x22222222}; /* patched: IAT slots of GetModuleHandleW, GetProcAddress */
static const U K[64]={0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2};
#define R(x,n) (((x)>>(n))|((x)<<(32-(n))))
static __attribute__((noinline)) void blk(U*h,const C*m){U w[64],v[8];for(int i=0;i<16;i++)w[i]=(U)m[4*i]<<24|m[4*i+1]<<16|m[4*i+2]<<8|m[4*i+3];
 for(int i=16;i<64;i++){U a=w[i-15],b=w[i-2];w[i]=w[i-16]+(R(a,7)^R(a,18)^a>>3)+w[i-7]+(R(b,17)^R(b,19)^b>>10);}
 for(int i=0;i<8;i++)v[i]=h[i];
 for(int i=0;i<64;i++){U t=v[7]+(R(v[4],6)^R(v[4],11)^R(v[4],25))+((v[4]&v[5])^(~v[4]&v[6]))+K[i]+w[i],s=(R(v[0],2)^R(v[0],13)^R(v[0],22))+((v[0]&v[1])^(v[0]&v[2])^(v[1]&v[2]));
  v[7]=v[6];v[6]=v[5];v[5]=v[4];v[4]=v[3]+t;v[3]=v[2];v[2]=v[1];v[1]=v[0];v[0]=t+s;}
 for(int i=0;i<8;i++)h[i]+=v[i];}
__declspec(dllexport) long derive(const W*name,void**sid){
 volatile C m[192]; U h[8]={0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19}; volatile C ia[6]; U n=0;
 if(!sid)return 0x80070057; *sid=0; if(!name||!name[0])return 0x80070057;
 for(int i=0;i<192;i++)m[i]=0; for(int i=0;i<6;i++)ia[i]=i==5?15:0;
 while(name[n]){W c=name[n];if(n>=64)return 0x80070057;if(c>='A'&&c<='Z')c+=32;m[2*n]=c;m[2*n+1]=c>>8;n++;}
 U len=2*n,tot=(len+9+63)/64*64; m[len]=0x80; m[tot-1]=len*8; m[tot-2]=len*8>>8;
 for(U i=0;i<tot;i+=64)blk(h,(C*)m+i);
 for(int i=0;i<8;i++)h[i]=__builtin_bswap32(h[i]);
 C*bp; __asm__ volatile("leaq %1,%0":"=r"(bp):"m"(rel)); int r0,r1; __asm__ volatile("movl (%2),%0\n\tmovl 4(%2),%1":"=&r"(r0),"=&r"(r1):"r"(bp));
 void*(*gm)(const W*)=*(void**)(bp+(long long)r0); void*(*gp)(void*,const char*)=*(void**)(bp+(long long)r1);
 long(*al)(void*,C,U,U,U,U,U,U,U,U,void**)=gp(gm((const W*)L"ntdll.dll"),"RtlAllocateAndInitializeSid");
 if(!al)return 0x80004001; return al((void*)ia,8,2,h[0],h[1],h[2],h[3],h[4],h[5],h[6],sid)<0?0x8007000e:0;}
int _DllMainCRTStartup(void*a,U b,void*c){return 1;}
