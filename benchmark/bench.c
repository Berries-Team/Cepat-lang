
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
static int64_t fib(int64_t n){return n<=1?n:fib(n-1)+fib(n-2);}
int main(int argc,char**argv){
 const char*m=argc>1?argv[1]:"";
 if(!strcmp(m,"startup")){printf("0\n");}
 else if(!strcmp(m,"loop")){int64_t acc=0;for(int64_t i=1;i<=200000000;i++)acc+=i*3-1;printf("%lld\n",(long long)acc);}
 else if(!strcmp(m,"loopdep")){uint64_t acc=88172645463325252ULL;for(uint64_t i=1;i<=200000000;i++)acc=acc*6364136223846793005ULL+i;printf("%lld\n",(long long)(int64_t)acc);}
 else if(!strcmp(m,"fib")){printf("%lld\n",(long long)fib(35));}
 else if(!strcmp(m,"array")){int64_t*a=malloc(1000000*sizeof(int64_t));for(int r=0;r<20;r++)for(int64_t i=0;i<1000000;i++)a[i]=i*37+r;int64_t tot=0;for(int64_t i=0;i<1000000;i++)tot+=a[i];printf("%lld\n",(long long)tot);free(a);}
 else if(!strcmp(m,"hash")){uint64_t h=1469598103934665603ULL;for(uint64_t i=0;i<100000000;i++)h=h*1099511628211ULL+i%251;printf("%lld\n",(long long)(int64_t)h);}
 else if(!strcmp(m,"alloc")){int64_t tot=0;for(int i=0;i<200000;i++){int64_t*p=malloc(4096);p[0]=i;tot+=p[0];free(p);}printf("%lld\n",(long long)tot);}
 else if(!strcmp(m,"string")){char*s=malloc(30001);size_t n=0;for(int i=0;i<30000;i++){s[n++]='A';s[n]=0;}printf("%zu\n",n);free(s);}
 else if(!strcmp(m,"fileio")){char buf[64];for(int i=0;i<2000;i++){FILE*f=fopen("sementara/bench_io.txt","w");fputs("vue-lang-benchmark-0123456789",f);fclose(f);f=fopen("sementara/bench_io.txt","r");size_t z=fread(buf,1,63,f);buf[z]=0;fclose(f);}printf("2000\n");}
 return 0;
}
