#include "window.h"
#include <stdio.h>
#include <stdlib.h>
#include <SDL2/SDL.h>
#include <SDL2/SDL_vulkan.h>

void strata_audio_close(void);
static SDL_Window *window;
VkSurfaceKHR strata_surface;
static VkSwapchainKHR chain;
static VkExtent2D extent;
static VkFormat format;
static VkImage *images;
static int dirty;
static SDL_GameController *controller;
static SDL_JoystickID controller_id = -1;

static void select_controller(void) {
    if (controller && SDL_GameControllerGetAttached(controller)) return;
    if (controller) SDL_GameControllerClose(controller);
    controller = NULL;
    controller_id = -1;
    int count = SDL_NumJoysticks();
    for (int i = 0; i < count; ++i) {
        if (!SDL_IsGameController(i)) continue;
        controller = SDL_GameControllerOpen(i);
        if (controller) {
            controller_id = SDL_JoystickInstanceID(SDL_GameControllerGetJoystick(controller));
            break;
        }
    }
}

VkResult strata_instance(VkInstance *instance, int windowed) {
    VkInstanceCreateInfo info = { .sType = VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO };
    const char *names[32];
    unsigned count = 32;
    if (windowed) {
        if (SDL_Init(SDL_INIT_VIDEO) < 0)
            goto fail;
        if (SDL_InitSubSystem(SDL_INIT_GAMECONTROLLER) == 0) select_controller();
        window = SDL_CreateWindow(windowed == 17 ? "Strata / Vault" : windowed == 15 ? "Strata / Relay" : windowed == 13 ? "Strata / Pulse" : "Strata / Valley road", SDL_WINDOWPOS_CENTERED,
            SDL_WINDOWPOS_CENTERED, 960, 540, SDL_WINDOW_VULKAN | SDL_WINDOW_RESIZABLE | SDL_WINDOW_ALLOW_HIGHDPI);
        if (!window || !SDL_Vulkan_GetInstanceExtensions(window, &count, names))
            goto fail;
        info.enabledExtensionCount = count;
        info.ppEnabledExtensionNames = names;
    }
    VkResult status = vkCreateInstance(&info, NULL, instance);
    if (status != VK_SUCCESS) {
        strata_shutdown(VK_NULL_HANDLE);
        return status;
    }
    if (window && !SDL_Vulkan_CreateSurface(window, *instance, &strata_surface)) {
        fprintf(stderr, "%s\n", SDL_GetError());
        strata_shutdown(*instance);
        return VK_ERROR_SURFACE_LOST_KHR;
    }
    return VK_SUCCESS;
fail:
    fprintf(stderr, "%s\n", SDL_GetError());
    strata_shutdown(VK_NULL_HANDLE);
    return VK_ERROR_INITIALIZATION_FAILED;
}

void strata_shutdown(VkInstance instance) {
    strata_audio_close();
    if (controller) SDL_GameControllerClose(controller);
    controller = NULL;
    controller_id = -1;
    if (strata_surface)
        vkDestroySurfaceKHR(instance, strata_surface, NULL);
    strata_surface = VK_NULL_HANDLE;
    if (instance)
        vkDestroyInstance(instance, NULL);
    if (window)
        SDL_DestroyWindow(window);
    window = NULL;
    SDL_Quit();
}

uint64_t strata_millis(void) {
    return SDL_GetTicks64();
}

static uint32_t key_bit(SDL_Scancode code) {
    if (code >= SDL_SCANCODE_A && code <= SDL_SCANCODE_Z)
        return 1u << (code - SDL_SCANCODE_A);
    switch (code) {
        case SDL_SCANCODE_SPACE: return 1u << 26;
        case SDL_SCANCODE_UP: return 1u << 27;
        case SDL_SCANCODE_DOWN: return 1u << 28;
        case SDL_SCANCODE_LEFT: return 1u << 29;
        case SDL_SCANCODE_RIGHT: return 1u << 30;
        default: return 0;
    }
}

int32_t strata_controls(uint32_t *held, uint32_t *pressed, int32_t *buttons, int32_t *edges,
                        int32_t *x, int32_t *y, int32_t *left, int32_t *right) {
    SDL_Event event;
    *edges = *buttons = *x = *y = *left = *right = 0;
    *pressed = 0;
    *held = 0;
    while (SDL_PollEvent(&event)) {
        if (event.type == SDL_QUIT || (event.type == SDL_KEYDOWN && event.key.keysym.sym == SDLK_ESCAPE))
            return -1;
        if (event.type == SDL_CONTROLLERDEVICEADDED || event.type == SDL_CONTROLLERDEVICEREMOVED) {
            SDL_JoystickID previous = controller_id;
            select_controller();
            if (previous != controller_id) *edges = 0;
        }
        if (event.type == SDL_CONTROLLERBUTTONDOWN && event.cbutton.which == controller_id && event.cbutton.button < 31)
            *edges |= 1 << event.cbutton.button;
        if (event.type == SDL_WINDOWEVENT && event.window.event == SDL_WINDOWEVENT_SIZE_CHANGED)
            dirty = 1;
        if (event.type == SDL_KEYDOWN && !event.key.repeat)
            *pressed |= key_bit(event.key.keysym.scancode);
    }
    if (controller && SDL_GetKeyboardFocus() == window) {
        for (int i = 0; i <= SDL_CONTROLLER_BUTTON_DPAD_RIGHT; ++i)
            if (SDL_GameControllerGetButton(controller, (SDL_GameControllerButton)i)) *buttons |= 1 << i;
        *x = SDL_GameControllerGetAxis(controller, SDL_CONTROLLER_AXIS_LEFTX);
        *y = SDL_GameControllerGetAxis(controller, SDL_CONTROLLER_AXIS_LEFTY);
        *left = SDL_GameControllerGetAxis(controller, SDL_CONTROLLER_AXIS_TRIGGERLEFT);
        *right = SDL_GameControllerGetAxis(controller, SDL_CONTROLLER_AXIS_TRIGGERRIGHT);
    } else {
        *edges = 0;
    }
    int length;
    const Uint8 *keys = SDL_GetKeyboardState(&length);
    for (int i = 0; i < length; ++i)
        if (keys[i]) *held |= key_bit((SDL_Scancode)i);
    return 0;
}

void strata_release_swapchain(VkDevice device) {
    if (chain)
        vkDestroySwapchainKHR(device, chain, NULL);
    free(images);
    images = NULL;
    chain = VK_NULL_HANDLE;
}

#define TRY(expr) do { VkResult r = (expr); if (r != VK_SUCCESS) return r; } while (0)

VkResult strata_size(VkPhysicalDevice physical, VkDevice device, uint32_t *width, uint32_t *height, int32_t *order) {
    int w, h;
    SDL_Vulkan_GetDrawableSize(window, &w, &h);
    if (w <= 0 || h <= 0 || (SDL_GetWindowFlags(window) & SDL_WINDOW_MINIMIZED)) {
        SDL_Delay(32);
        return VK_NOT_READY;
    }
    if (!chain || dirty) {
        VkSurfaceCapabilitiesKHR caps;
        TRY(vkGetPhysicalDeviceSurfaceCapabilitiesKHR(physical, strata_surface, &caps));
        extent = caps.currentExtent;
        if (extent.width == UINT32_MAX) {
            extent.width = SDL_clamp((uint32_t)w, caps.minImageExtent.width, caps.maxImageExtent.width);
            extent.height = SDL_clamp((uint32_t)h, caps.minImageExtent.height, caps.maxImageExtent.height);
        }
        if (!extent.width || !extent.height) {
            SDL_Delay(32);
            return VK_NOT_READY;
        }
        if ((uint64_t)extent.width * extent.height > 3840 * 2160 ||
            !(caps.supportedUsageFlags & VK_IMAGE_USAGE_TRANSFER_DST_BIT))
            return VK_ERROR_FEATURE_NOT_PRESENT;
        VkSurfaceFormatKHR formats[128];
        uint32_t count = 128;
        TRY(vkGetPhysicalDeviceSurfaceFormatsKHR(physical, strata_surface, &count, formats));
        format = VK_FORMAT_UNDEFINED;
        for (uint32_t i = 0; i < count; ++i) {
            VkFormat candidate = formats[i].format;
            if (formats[i].colorSpace == VK_COLOR_SPACE_SRGB_NONLINEAR_KHR &&
                (candidate == VK_FORMAT_B8G8R8A8_UNORM || candidate == VK_FORMAT_R8G8B8A8_UNORM ||
                 candidate == VK_FORMAT_B8G8R8A8_SRGB || candidate == VK_FORMAT_R8G8B8A8_SRGB)) {
                format = candidate;
                break;
            }
        }
        if (format == VK_FORMAT_UNDEFINED)
            return VK_ERROR_FORMAT_NOT_SUPPORTED;
        uint32_t n = caps.minImageCount + 1;
        if (caps.maxImageCount && n > caps.maxImageCount)
            n = caps.maxImageCount;
        VkSwapchainCreateInfoKHR info = {
            .sType = VK_STRUCTURE_TYPE_SWAPCHAIN_CREATE_INFO_KHR,
            .surface = strata_surface, .minImageCount = n, .imageFormat = format,
            .imageColorSpace = VK_COLOR_SPACE_SRGB_NONLINEAR_KHR,
            .imageExtent = extent, .imageArrayLayers = 1,
            .imageUsage = VK_IMAGE_USAGE_TRANSFER_DST_BIT,
            .preTransform = caps.currentTransform,
            .compositeAlpha = caps.supportedCompositeAlpha & (0u - caps.supportedCompositeAlpha),
            .presentMode = VK_PRESENT_MODE_FIFO_KHR, .clipped = VK_TRUE, .oldSwapchain = chain
        };
        TRY(vkDeviceWaitIdle(device));
        VkSwapchainKHR replacement;
        TRY(vkCreateSwapchainKHR(device, &info, NULL, &replacement));
        strata_release_swapchain(device);
        chain = replacement;
        TRY(vkGetSwapchainImagesKHR(device, chain, &n, NULL));
        images = calloc(n, sizeof(*images));
        if (!images) return VK_ERROR_OUT_OF_HOST_MEMORY;
        TRY(vkGetSwapchainImagesKHR(device, chain, &n, images));
        fprintf(stderr, "Swapchain %ux%u images=%u\n", extent.width, extent.height, n);
        dirty = 0;
    }
    *width = extent.width;
    *height = extent.height;
    *order = format == VK_FORMAT_B8G8R8A8_UNORM || format == VK_FORMAT_B8G8R8A8_SRGB ? 2 : 1;
    return VK_SUCCESS;
}

VkResult strata_swap(VkDevice device, VkQueue queue, VkCommandPool pool, VkCommandBuffer cmd,
                     VkBuffer buffer, VkFence fence) {
    uint32_t index;
    TRY(vkResetFences(device, 1, &fence));
    VkResult acquired = vkAcquireNextImageKHR(device, chain, 250000000, VK_NULL_HANDLE, fence, &index);
    if (acquired == VK_ERROR_OUT_OF_DATE_KHR || acquired == VK_TIMEOUT) {
        dirty = 1;
        return VK_NOT_READY;
    }
    if (acquired != VK_SUCCESS && acquired != VK_SUBOPTIMAL_KHR)
        return acquired;
    TRY(vkWaitForFences(device, 1, &fence, VK_TRUE, UINT64_MAX));
    TRY(vkResetCommandPool(device, pool, 0));
    VkCommandBufferBeginInfo begin = { .sType = VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO };
    TRY(vkBeginCommandBuffer(cmd, &begin));
    VkImageMemoryBarrier barrier = {
        .sType = VK_STRUCTURE_TYPE_IMAGE_MEMORY_BARRIER,
        .srcQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED, .dstQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED,
        .image = images[index], .subresourceRange = { VK_IMAGE_ASPECT_COLOR_BIT, 0, 1, 0, 1 },
        .oldLayout = VK_IMAGE_LAYOUT_UNDEFINED, .newLayout = VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
        .dstAccessMask = VK_ACCESS_TRANSFER_WRITE_BIT
    };
    VkMemoryBarrier ready = {
        .sType = VK_STRUCTURE_TYPE_MEMORY_BARRIER, .srcAccessMask = VK_ACCESS_SHADER_WRITE_BIT,
        .dstAccessMask = VK_ACCESS_TRANSFER_READ_BIT
    };
    vkCmdPipelineBarrier(cmd, VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT, VK_PIPELINE_STAGE_TRANSFER_BIT,
        0, 1, &ready, 0, NULL, 1, &barrier);
    VkBufferImageCopy copy = {
        .imageSubresource = { VK_IMAGE_ASPECT_COLOR_BIT, 0, 0, 1 },
        .imageExtent = { extent.width, extent.height, 1 }
    };
    vkCmdCopyBufferToImage(cmd, buffer, images[index], VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, 1, &copy);
    barrier.srcAccessMask = VK_ACCESS_TRANSFER_WRITE_BIT;
    barrier.dstAccessMask = 0;
    barrier.oldLayout = VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL;
    barrier.newLayout = VK_IMAGE_LAYOUT_PRESENT_SRC_KHR;
    vkCmdPipelineBarrier(cmd, VK_PIPELINE_STAGE_TRANSFER_BIT, VK_PIPELINE_STAGE_BOTTOM_OF_PIPE_BIT,
        0, 0, NULL, 0, NULL, 1, &barrier);
    TRY(vkEndCommandBuffer(cmd));
    VkSubmitInfo submit = {
        .sType = VK_STRUCTURE_TYPE_SUBMIT_INFO, .commandBufferCount = 1, .pCommandBuffers = &cmd
    };
    TRY(vkResetFences(device, 1, &fence));
    TRY(vkQueueSubmit(queue, 1, &submit, fence));
    TRY(vkWaitForFences(device, 1, &fence, VK_TRUE, UINT64_MAX));
    VkPresentInfoKHR present = {
        .sType = VK_STRUCTURE_TYPE_PRESENT_INFO_KHR, .swapchainCount = 1,
        .pSwapchains = &chain, .pImageIndices = &index
    };
    VkResult status = vkQueuePresentKHR(queue, &present);
    if (status == VK_ERROR_OUT_OF_DATE_KHR || status == VK_SUBOPTIMAL_KHR) {
        dirty = 1;
        return VK_NOT_READY;
    }
    if (acquired == VK_SUBOPTIMAL_KHR) dirty = 1;
    return status;
}
