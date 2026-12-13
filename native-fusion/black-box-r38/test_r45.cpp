#include "trt.h"
#include "x86_cpu.h"
#include <cassert>
#include <cstdio>
#include <initializer_list>
#include <sys/mman.h>
extern "C" u32 x86_dispatch_import(x86_context*,int,const char*,const char*,int*,int*);
extern "C" int x86_arg_count(const char*,const char*);
static void* alloc(size_t n,u64){void* p=mmap(nullptr,n,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS,-1,0);return p==MAP_FAILED?nullptr:p;}
static int protect(void*,size_t,unsigned){return 0;}
static void release(void* p,size_t n){if(p&&n)munmap(p,n);}
static void log(const char* s){puts(s);}
static u32 call(x86_context& c,const char* mod,const char* name,std::initializer_list<u32> a){unsigned i=1;for(auto v:a)x86_mem_write32(&c,c.regs.esp+4*i++,v);int n=-1,cc=-1;auto r=x86_dispatch_import(&c,-1,mod,name,&n,&cc);assert(n==int(a.size())&&!cc);return r;}
static void paint_test(bool jit){
 x86_context c{};x86_cpu_init(&c);c.log=log;c.jit_enabled=jit;c.running=1;assert(x86_mem_commit(&c,0x10000,0x40000)==0);c.regs.esp=0x3f000;
 // A stdcall window callback: accept WM_NCCREATE, return zero otherwise.
 const u8 code[]={0x31,0xc0,0x81,0x7c,0x24,0x08,0x81,0,0,0,0x0f,0x94,0xc0,0xc2,0x10,0};
 xg_write(&c,0x11000,code,sizeof code);const char* title=jit?"NF R45 cache":"NF R45 interp";xg_write(&c,0x12000,title,strlen(title)+1);
 x86_mem_write32(&c,0x13004,0x11000);x86_mem_write32(&c,0x13024,0x12000);
 auto atom=call(c,"user32.dll","RegisterClassA",{0x13000});assert(atom>=0xc000);
 auto hwnd=call(c,"user32.dll","CreateWindowExA",{0,atom,0x12000,0,0,0,800,600,0,0,0,0});assert(hwnd);
 const char word[]="French",lower[]="french",key[]="NF_R45_TEST";
 xg_write(&c,0x15000,word,sizeof word);xg_write(&c,0x15100,lower,sizeof lower);xg_write(&c,0x15200,key,sizeof key);
 assert(call(c,"kernel32.dll","CompareStringA",{0x0409,1,0x15000,6,0x15100,6})==2);
 assert(call(c,"kernel32.dll","GetStringTypeA",{0x0409,1,0x15000,6,0x15300}));
 assert(call(c,"kernel32.dll","SetEnvironmentVariableA",{0x15200,0x15000}));
 assert(call(c,"kernel32.dll","GetEnvironmentVariableA",{0x15200,0x15400,32})==6);
 char answer[7]{};xg_read(&c,0x15400,answer,sizeof answer);assert(!strcmp(answer,word));
 assert(call(c,"kernel32.dll","SetEnvironmentVariableA",{0x15200,0}));
 const u32 p=0x14000;const u32 before=0x11223344,after=0x55667788,after2=0xaabbccdd;
 x86_mem_write32(&c,p-4,before);x86_mem_write32(&c,p+64,after);x86_mem_write32(&c,p+68,after2);
 auto hdc=call(c,"user32.dll","BeginPaint",{hwnd,p});assert(hdc);
 assert(x86_mem_read32(&c,p-4)==before&&x86_mem_read32(&c,p+64)==after&&x86_mem_read32(&c,p+68)==after2);
 assert(x86_mem_read32(&c,p)==hdc&&x86_mem_read32(&c,p+4)==1);
 assert(x86_mem_read32(&c,p+16)==800&&x86_mem_read32(&c,p+20)==600);
 assert(call(c,"user32.dll","EndPaint",{hwnd,p})==1);
 assert(x86_mem_read32(&c,p-4)==before&&x86_mem_read32(&c,p+64)==after&&x86_mem_read32(&c,p+68)==after2);
 assert(call(c,"user32.dll","BeginPaint",{hwnd,0})==0&&c.last_error==87);
 assert(call(c,"user32.dll","EndPaint",{hwnd,0})==0&&c.last_error==87);
 assert(call(c,"user32.dll","DestroyWindow",{hwnd}));
 puts(jit?"PASS: cached PE32 PAINTSTRUCT, rectangle and canaries":"PASS: interpreter PE32 PAINTSTRUCT, rectangle and canaries");x86_mem_free(&c);
}
int main(){trt_backend be{};be.alloc=alloc;be.protect=protect;be.release=release;be.log=log;trt_bridge_boot(&be);trt_bridge_register_kernel32();trt_bridge_register_user32();
 assert(x86_arg_count("kernel32.dll","GetEnvironmentVariableA")==3);assert(x86_arg_count("kernel32.dll","CompareStringA")==6);puts("PASS: environment and NLS argument counts");paint_test(false);paint_test(true);puts("R45 ABI ALL PASS");}
