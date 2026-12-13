#include "nf_uwp_display_modes.h"
#include <cassert>
#include <cstdio>
int main(){
 using namespace nf_uwp_modes;
 Mode m{},all[9]{};
 assert(enumerate(0,22,1920,1080,all)==8);
 assert(get(0,22,0,1920,1080,m)&&m.width==640&&m.height==480);
 assert(get(0,22,1,1920,1080,m)&&m.width==800&&m.height==600);
 assert(get(0,22,2,1920,1080,m)&&m.width==1024&&m.height==768);
 assert(!get(0,22,8,1920,1080,m));
 assert(enumerate(0,22,1366,768,all)==9);
 assert(get(0,22,8,1366,768,m)&&m.width==1366&&m.height==768);
 assert(enumerate(0,22,3840,2160,all)==8);
 assert(enumerate(1,22,1920,1080,nullptr)==0);
 assert(enumerate(0,21,1920,1080,nullptr)==0);
 assert(enumerate(0,22,0,1080,nullptr)==0);
 assert(!get(0,22,0,0,1080,m));
 for(unsigned i=0;i<8;i++){assert(get(0,22,i,1920,1080,m));assert(fits(m.width,m.height)&&m.refresh==60&&m.format==22);}
 puts("PASS: virtual legacy modes, native deduplication, invalid inputs, allocation bounds");
}
