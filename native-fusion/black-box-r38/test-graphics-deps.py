#!/usr/bin/env python3
"""Check the real Linux graphics dependencies before downloading the UWP SDK."""
import re, subprocess, sys, tempfile
from pathlib import Path
src=Path(sys.argv[1]).resolve()
def run(*args):
 print('+',*map(str,args),flush=True)
 subprocess.run(list(map(str,args)),cwd=src,check=True)
run('pkg-config','--modversion','vulkan')
run('glslangValidator','--version')
run('clang++','-std=c++20','-fsyntax-only','tests/test_d3d.cpp')
run('clang++','-std=c++20','-fsyntax-only','tests/test_vulkan.cpp')
probe=r'''
#include <vulkan/vulkan.h>
#include <cstdio>
#include <vector>
int main() {
 VkApplicationInfo ai{};
 ai.sType=VK_STRUCTURE_TYPE_APPLICATION_INFO;
 ai.apiVersion=VK_API_VERSION_1_2;
 VkInstanceCreateInfo ci{};
 ci.sType=VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO;
 ci.pApplicationInfo=&ai;
 VkInstance instance{};
 if(vkCreateInstance(&ci,nullptr,&instance)!=VK_SUCCESS) return 1;
 uint32_t n=0;
 if(vkEnumeratePhysicalDevices(instance,&n,nullptr)!=VK_SUCCESS || !n) {
  vkDestroyInstance(instance,nullptr); return 2;
 }
 std::vector<VkPhysicalDevice> devices(n);
 if(vkEnumeratePhysicalDevices(instance,&n,devices.data())!=VK_SUCCESS) {
  vkDestroyInstance(instance,nullptr); return 3;
 }
 bool ok=false;
 for(auto d:devices) {
  VkPhysicalDeviceProperties p{}; VkPhysicalDeviceFeatures f{};
  vkGetPhysicalDeviceProperties(d,&p); vkGetPhysicalDeviceFeatures(d,&f);
  uint32_t qn=0; vkGetPhysicalDeviceQueueFamilyProperties(d,&qn,nullptr);
  std::vector<VkQueueFamilyProperties> q(qn);
  vkGetPhysicalDeviceQueueFamilyProperties(d,&qn,q.data());
  bool compute=false;
  for(const auto& x:q) if(x.queueCount && (x.queueFlags&VK_QUEUE_COMPUTE_BIT)) compute=true;
  bool match=p.deviceType==VK_PHYSICAL_DEVICE_TYPE_CPU && compute &&
    f.shaderStorageImageReadWithoutFormat && f.shaderStorageImageWriteWithoutFormat;
  std::printf("Vulkan device: %s, compute=%d, storage-read=%d, storage-write=%d\n",
   p.deviceName,int(compute),int(f.shaderStorageImageReadWithoutFormat),int(f.shaderStorageImageWriteWithoutFormat));
  ok |= match;
 }
 vkDestroyInstance(instance,nullptr);
 return ok?0:4;
}
'''
gate=(src/'tests/test_d3d.cpp').read_text()
m=re.search(r'const char\* pass_macros\[11\]\s*=\s*\{(.*?)\};',gate,re.S)
if not m: raise SystemExit('Upstream shader list changed: audit needed')
macros=re.findall(r'"(TFX_FG_PASS_[A-Z_]+)"',m.group(1))
if len(macros)!=11 or len(set(macros))!=11: raise SystemExit('Unexpected shader inventory')
with tempfile.TemporaryDirectory(prefix='nf-vulkan-') as td:
 tmp=Path(td)
 (tmp/'probe.cpp').write_text(probe)
 run('clang++','-std=c++20',tmp/'probe.cpp','-lvulkan','-o',tmp/'probe')
 run(tmp/'probe')
 inc=src/'src/trt/fsr3_fg'
 for macro in macros:
  spv=tmp/(macro+'.spv')
  run('glslangValidator','-D','-S','comp','-e','CS','-V','--hlsl-offsets',
      '--shift-cbuffer-binding','comp','0','--shift-texture-binding','comp','16',
      '--shift-image-binding','comp','32','--shift-uav-binding','comp','32',
      '--shift-sampler-binding','comp','48','-I'+str(inc),'-D'+macro+'=1',
      inc/'tfx_fg.hlsl','-o',spv)
  if spv.read_bytes()[:4]!=b'\x03\x02\x23\x07': raise SystemExit('Invalid SPIR-V: '+macro)
 print('PASS: Vulkan headers, CPU device and all 11 upstream HLSL shader compilations')
