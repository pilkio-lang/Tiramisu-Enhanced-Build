#include "nf_uwp_launch_policy.h"
#include "nf_uwp_display_modes.h"
#include <cassert>
#include <cstdio>
int main(){
 using namespace nf_uwp_launch;
 assert(use_cache(false));assert(!use_cache(true));
 assert(!log_timer_success(0));unsigned kept=0;
 for(unsigned i=1;i<=1266;++i)kept+=log_timer_success(i);
 assert(kept==17);assert(log_timer_success(128));assert(!log_timer_success(127));
 using namespace nf_uwp_modes;
 assert(legacy[0].width==640&&legacy[0].height==480&&legacy[0].format==22);
 const unsigned w[]={640,800,1024,1280,1280},h[]={480,600,768,960,1024};
 Mode modes[9]{};auto n=enumerate(0,22,1920,1080,modes);assert(n==8);
 for(unsigned j=0;j<5;++j){bool found=false;for(unsigned i=0;i<n;++i)found|=modes[i].width==w[j]&&modes[i].height==h[j];assert(found);}
 assert(!get(0,22,n,1920,1080,modes[0]));
 printf("PASS: CPU policy, timer success sampling (%u/1266), all 5 historical modes, virtual desktop, invalid mode\n",kept);
}
