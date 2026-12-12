#pragma once
#include <vulkan/vulkan_core.h>

extern VkSurfaceKHR strata_surface;
VkResult strata_instance(VkInstance *instance, int windowed);
void strata_shutdown(VkInstance instance);
void strata_release_swapchain(VkDevice device);
VkResult strata_size(VkPhysicalDevice physical, VkDevice device, uint32_t *width, uint32_t *height, int32_t *order);
VkResult strata_swap(VkDevice device, VkQueue queue, VkCommandPool pool, VkCommandBuffer cmd,
                     VkBuffer buffer, VkFence fence);
