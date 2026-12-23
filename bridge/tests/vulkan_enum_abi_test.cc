#include "../nbshim/jni/vulkan_enum_abi.h"
#include <cassert>
#include <cstdio>
#include <initializer_list>
static const char* actual;
static int type;
static uint32_t length;
static void* mock(void* handle,const char*,const char* shorty,uint32_t len,int t) {
  actual=shorty; length=len; type=t; return handle;
}
int main() {
  const char* names[]={"vkEnumerateInstanceLayerProperties","vkEnumerateInstanceExtensionProperties",
      "vkEnumerateDeviceLayerProperties","vkEnumerateDeviceExtensionProperties"};
  const char* signatures[]={"IJJ","IJJJ","IJJJ","IJJJJ"};
  int x;
  for(int i=0;i<4;++i) {
    assert(DispatchVulkanEnumeration(mock,&x,names[i],nullptr,0,1)==&x);
    assert(strcmp(actual,signatures[i])==0 && type==2 && length==strlen(signatures[i]));
    DispatchVulkanEnumeration(mock,&x,names[i],"V",1,1);
    assert(strcmp(actual,"V")==0 && type==1 && length==1);
  }
  for (const char* name : {"vkGetInstanceProcAddr", "vkGetDeviceProcAddr", "JNI_OnLoad", "ANativeActivity_onCreate", "vkEnumerateInstanceLayerPropertiesBogus"}) {
    DispatchVulkanEnumeration(mock,&x,name,nullptr,0,1);
    assert(!actual && type==1 && length==0);
  }
  puts("all enumeration dispatch checks passed");
}
