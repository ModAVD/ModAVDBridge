#pragma once
#include <stdint.h>
#include <string.h>
// Plain LP64 Vulkan enumeration has only integer and pointer arguments.
// The Android CriticalNative ABI has no implicit JNIEnv/jclass arguments.
// Never apply this mapping to JNI calls, arbitrary symbols or function-pointer results.
inline const char* VulkanEnumSignature(const char* name, const char* shorty) {
    if (!name || shorty) return nullptr;
    if (!strcmp(name, "vkEnumerateInstanceLayerProperties")) return "IJJ";
    if (!strcmp(name, "vkEnumerateInstanceExtensionProperties")) return "IJJJ";
    if (!strcmp(name, "vkEnumerateDeviceLayerProperties")) return "IJJJ";
    if (!strcmp(name, "vkEnumerateDeviceExtensionProperties")) return "IJJJJ";
    return nullptr;
}
using GetTypedTrampoline = void* (*)(void*, const char*, const char*, uint32_t, int);
// Forward all non-enumeration requests unchanged. In particular, do not return
// null or fabricate enumeration results for a real Vulkan layer.
inline void* DispatchVulkanEnumeration(GetTypedTrampoline real, void* handle,
    const char* name, const char* shorty, uint32_t len, int call_type) {
    const char* signature = VulkanEnumSignature(name, shorty);
    return signature ? real(handle, name, signature, static_cast<uint32_t>(strlen(signature)), 2)
                     : real(handle, name, shorty, len, call_type);
}
