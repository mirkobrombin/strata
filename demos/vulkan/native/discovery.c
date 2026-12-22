#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include "window.h"

extern int32_t strata_queue(int32_t type, uint32_t flags, uint32_t count);

extern int32_t strata_render(void *, uint32_t, int32_t);

int32_t strata_discover(int32_t mode) {
    VkInstance instance;
    VkResult status = strata_instance(&instance, (mode == 5 || mode == 13 || mode == 15 || mode == 17) ? mode : 0);
    if (status != VK_SUCCESS)
        return status;

    uint32_t count = 0;
    VkPhysicalDevice *devices = NULL;
    int32_t best = 0;
    VkPhysicalDevice selected = NULL;
    uint32_t family = 0;
    status = vkEnumeratePhysicalDevices(instance, &count, NULL);
    if (status != VK_SUCCESS || !count)
        goto done;
    devices = calloc(count, sizeof(*devices));
    if (!devices) {
        status = VK_ERROR_OUT_OF_HOST_MEMORY;
        goto done;
    }
    status = vkEnumeratePhysicalDevices(instance, &count, devices);
    if (status != VK_SUCCESS)
        goto done;

    for (uint32_t i = 0; i < count; ++i) {
        VkPhysicalDeviceProperties props;
        vkGetPhysicalDeviceProperties(devices[i], &props);
        fprintf(stderr, "%s Vulkan %u.%u.%u driver %u\n", props.deviceName,
               VK_VERSION_MAJOR(props.apiVersion), VK_VERSION_MINOR(props.apiVersion),
               VK_VERSION_PATCH(props.apiVersion), props.driverVersion);
        uint32_t families = 0;
        vkGetPhysicalDeviceQueueFamilyProperties(devices[i], &families, NULL);
        if (!families)
            continue;
        VkQueueFamilyProperties *queues = calloc(families, sizeof(*queues));
        if (!queues) {
            status = VK_ERROR_OUT_OF_HOST_MEMORY;
            goto done;
        }
        vkGetPhysicalDeviceQueueFamilyProperties(devices[i], &families, queues);
        for (uint32_t j = 0; j < families; ++j) {
            int32_t score = strata_queue(props.deviceType, queues[j].queueFlags, queues[j].queueCount);
            fprintf(stderr, "  family %u flags %#x queues %u score %d\n", j, queues[j].queueFlags,
                   queues[j].queueCount, score);
            if (mode && !(queues[j].queueFlags & VK_QUEUE_COMPUTE_BIT))
                continue;
            if (mode == 2 && props.deviceType != VK_PHYSICAL_DEVICE_TYPE_CPU)
                continue;
            if (strata_surface) {
                VkBool32 supported = VK_FALSE;
                if (vkGetPhysicalDeviceSurfaceSupportKHR(devices[i], j, strata_surface, &supported) != VK_SUCCESS || !supported)
                    continue;
            }
            if (score > best) {
                best = score;
                selected = devices[i];
                family = j;
            }
        }
        free(queues);
    }
    if (mode && selected)
        status = strata_render(selected, family, mode);
done:
    free(devices);
    strata_shutdown(instance);
    return status == VK_SUCCESS ? best : (status == VK_INCOMPLETE ? -10000 : status);
}
