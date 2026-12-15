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
 // R50 adds the native 4K mode, retaining the eight legacy entries.
 assert(enumerate(0,22,3840,2160,all)==9);
 assert(enumerate(0,22,3840,2160,nullptr)==9);
 assert(get(0,22,8,3840,2160,m)&&m.width==3840&&m.height==2160&&m.refresh==60&&m.format==22);
 assert(all[8].width==3840&&all[8].height==2160&&all[8].refresh==60&&all[8].format==22);
 assert(!get(0,22,9,3840,2160,m));
 for(unsigned i=0;i<8;i++){assert(all[i].width==legacy[i].width&&all[i].height==legacy[i].height&&all[i].refresh==legacy[i].refresh&&all[i].format==legacy[i].format);}
 assert(enumerate(0,22,4096,4096,all)==9);
 assert(get(0,22,8,4096,4096,m)&&m.width==4096&&m.height==4096);
 assert(enumerate(0,22,4097,2160,all)==8);
 assert(enumerate(0,22,3840,4097,all)==8);
 assert(!get(0,22,8,4097,2160,m));
 assert(!get(0,22,8,3840,4097,m));
 assert(surface_fits(2048,2048,false)&&!surface_fits(2049,2048,false));
 assert(surface_fits(3840,2160,true)&&!surface_fits(3840,2160,false));
 assert(!surface_fits(0,2160,true)&&!surface_fits(3840,0,true));
 assert(enumerate(1,22,1920,1080,nullptr)==0);
 assert(enumerate(0,21,1920,1080,nullptr)==0);
 assert(enumerate(0,22,0,1080,nullptr)==0);
 assert(!get(0,22,0,0,1080,m));
 for(unsigned i=0;i<8;i++){assert(get(0,22,i,1920,1080,m));assert(fits(m.width,m.height)&&m.refresh==60&&m.format==22);}
 puts("PASS: virtual legacy modes, native deduplication, invalid inputs, allocation bounds");
}
