#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "window.h"
#include "studio.h"
#include "terrain.h"
#include "mesh.h"
#include "canvas.h"
#include "vault.h"
#include "atrium.h"
#include "film.h"

typedef struct {
    uint32_t op, source, aux, target;
} Kernel;

typedef struct {
    float x, y, z, yaw;
    uint32_t sequence;
} History;

typedef struct {
    Kernel kernel;
    uint32_t width, height;
} Dispatch;

#define CHECK(call) do { VkResult r = (call); if (r != VK_SUCCESS) { \
    fprintf(stderr, "%s returned %d\n", #call, r); return r; } } while (0)

typedef struct {
    VkCommandPool pool;
    VkCommandBuffer cmd;
    VkFence fence;
} Transfer;

typedef struct {
    float x, y, z;
    int32_t state, gates, ticks;
} Course;

typedef struct {
    float x,y,z,rain,wet,time;
} Weather;

typedef struct {
    Weather weather;
    Course course;
    History history;
    Dispatch passes[16];
    uint32_t passCount;
    int32_t *archive;
    Transfer transfers[2];
    unsigned next;
    int32_t origin, paged;
    uint32_t staging[8321];
    VkPhysicalDevice physical;
    VkDevice device;
    VkQueue queue;
    uint32_t family;
    VkBuffer buffer;
    VkDeviceMemory memory;
    VkDeviceSize size, output;
    VkDescriptorSetLayout bindings;
    VkDescriptorPool descriptors;
    VkDescriptorSet set;
    VkPipelineLayout layout;
    VkShaderModule shader;
    VkPipeline pipeline;
    VkQueryPool queries;
    float period;
    uint64_t mask;
    uint32_t samples;
    int32_t mode;
    VkCommandPool commands;
    VkFence fence;
    VkCommandBuffer cmd;
} Frame;

typedef struct {
    uint32_t width, height;
    float first, second, z, yaw, pitch, roll;
    int32_t drive, origin, paged;
    Course course;
    Weather weather;
    Kernel kernel;
    History history;
} Parameters;

_Static_assert(sizeof(Parameters) == 128, "shader parameter layout");

void strata_history(uint64_t handle, double x, double y, double z, double yaw, uint32_t sequence) {
    Frame *f = (Frame *)(uintptr_t)handle;
    f->history = (History){x, y, z, yaw, sequence};
}

int32_t strata_pass(uint64_t handle, uint32_t op, uint32_t width, uint32_t height,
                    uint32_t source, uint32_t aux, uint32_t target) {
    Frame *f = (Frame *)(uintptr_t)handle;
    uint64_t words = f->size / 4;
    if (f->passCount >= 16 || !width || !height || width > 3840 || height > 2160 ||
        source >= words || aux >= words || target >= words ||
        (uint64_t)target + (uint64_t)width * height > words)
        return VK_ERROR_INITIALIZATION_FAILED;
    f->passes[f->passCount++] = (Dispatch){{op, source, aux, target}, width, height};
    return VK_SUCCESS;
}

int32_t strata_open(void *physical, uint32_t family, uint64_t *handle) {
    Frame *f = calloc(1, sizeof(*f));
    if (!f)
        return VK_ERROR_OUT_OF_HOST_MEMORY;
    *handle = (uintptr_t)f;
    f->physical = physical;
    f->family = family;
    float priority = 1;
    VkDeviceQueueCreateInfo queue = {
        .sType = VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO,
        .queueFamilyIndex = family, .queueCount = 1, .pQueuePriorities = &priority
    };
    VkDeviceCreateInfo device = {
        .sType = VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO,
        .queueCreateInfoCount = 1, .pQueueCreateInfos = &queue
    };
    const char *extension = VK_KHR_SWAPCHAIN_EXTENSION_NAME;
    if (strata_surface) {
        device.enabledExtensionCount = 1;
        device.ppEnabledExtensionNames = &extension;
    }
    VkDevice created;
    CHECK(vkCreateDevice(physical, &device, NULL, &created));
    f->device = created;
    vkGetDeviceQueue(created, family, 0, &f->queue);
    VkPhysicalDeviceProperties props;
    vkGetPhysicalDeviceProperties(physical, &props);
    fprintf(stderr, "Dispatch device %s\n", props.deviceName);
    return VK_SUCCESS;
}

void strata_profile(uint64_t handle, int32_t mode) {
    Frame *f = (Frame *)(uintptr_t)handle;
    uint32_t count = 0;
    vkGetPhysicalDeviceQueueFamilyProperties(f->physical, &count, NULL);
    if (f->family >= count) return;
    VkQueueFamilyProperties *families = calloc(count, sizeof(*families));
    if (!families) return;
    vkGetPhysicalDeviceQueueFamilyProperties(f->physical, &count, families);
    uint32_t bits = families[f->family].timestampValidBits;
    free(families);
    if (!bits || bits > 64) return;
    VkPhysicalDeviceProperties props;
    vkGetPhysicalDeviceProperties(f->physical, &props);
    VkQueryPoolCreateInfo info = {
        .sType = VK_STRUCTURE_TYPE_QUERY_POOL_CREATE_INFO,
        .queryType = VK_QUERY_TYPE_TIMESTAMP, .queryCount = 2
    };
    VkQueryPool queries;
    if (vkCreateQueryPool(f->device, &info, NULL, &queries) != VK_SUCCESS) return;
    f->queries = queries;
    f->period = props.limits.timestampPeriod;
    f->mask = UINT64_MAX >> (64 - bits);
    f->mode = mode;
    fprintf(stderr, "Timestamp bits=%u ns_per_tick=%.9g\n", bits, f->period);
}

int32_t strata_profiling(uint64_t handle) {
    return ((Frame *)(uintptr_t)handle)->queries != VK_NULL_HANDLE;
}

void strata_measurement(uint64_t handle, uint64_t start, uint64_t end, uint32_t w, uint32_t h) {
    Frame *f = (Frame *)(uintptr_t)handle;
    uint64_t values[2];
    if (vkGetQueryPoolResults(f->device, f->queries, 0, 2, sizeof(values), values,
            sizeof(uint64_t), VK_QUERY_RESULT_64_BIT) != VK_SUCCESS) return;
    double elapsed = (double)((values[1] - values[0]) & f->mask) * f->period;
    fprintf(stderr, "DispatchTime %d %u %u %u %" PRIu64 " %" PRIu64 " %.0f %" PRIu64 "\n",
            f->mode, f->samples++, w, h, start, end - start, elapsed, (uint64_t)f->size);
}

int32_t strata_storage(uint64_t handle, uint32_t size) {
    Frame *f = (Frame *)(uintptr_t)handle;
    VkPhysicalDeviceProperties props;
    vkGetPhysicalDeviceProperties(f->physical, &props);
    if (!size || size > props.limits.maxStorageBufferRange) return VK_ERROR_OUT_OF_DEVICE_MEMORY;
    f->size = size;
    VkBufferCreateInfo buffer = {
        .sType = VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO,
        .size = size, .usage = VK_BUFFER_USAGE_STORAGE_BUFFER_BIT | VK_BUFFER_USAGE_TRANSFER_SRC_BIT | VK_BUFFER_USAGE_TRANSFER_DST_BIT
    };
    CHECK(vkCreateBuffer(f->device, &buffer, NULL, &f->buffer));
    VkMemoryRequirements needs;
    vkGetBufferMemoryRequirements(f->device, f->buffer, &needs);
    VkPhysicalDeviceMemoryProperties memory;
    vkGetPhysicalDeviceMemoryProperties(f->physical, &memory);
    VkMemoryPropertyFlags flags = VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT | VK_MEMORY_PROPERTY_HOST_COHERENT_BIT;
    for (uint32_t i = 0; i < memory.memoryTypeCount; ++i) {
        if (!(needs.memoryTypeBits & (1u << i)) || (memory.memoryTypes[i].propertyFlags & flags) != flags)
            continue;
        VkMemoryAllocateInfo alloc = {
            .sType = VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO,
            .allocationSize = needs.size, .memoryTypeIndex = i
        };
        CHECK(vkAllocateMemory(f->device, &alloc, NULL, &f->memory));
        return vkBindBufferMemory(f->device, f->buffer, f->memory, 0);
    }
    return VK_ERROR_FEATURE_NOT_PRESENT;
}

int32_t strata_upload(uint64_t handle, uint32_t offset, uint32_t length) {
    Frame *f = (Frame *)(uintptr_t)handle;
    if ((uint64_t)offset + length > f->size)
        return VK_ERROR_INITIALIZATION_FAILED;
    void *bytes;
    CHECK(vkMapMemory(f->device, f->memory, 0, f->size, 0, &bytes));
    size_t read = fread((uint8_t *)bytes + offset, 1, length, stdin);
    vkUnmapMemory(f->device, f->memory);
    return read == length && !ferror(stdin) ? VK_SUCCESS : VK_ERROR_INITIALIZATION_FAILED;
}

int32_t strata_pipeline(uint64_t handle, int32_t mode) {
    Frame *f = (Frame *)(uintptr_t)handle;
    VkDescriptorSetLayoutBinding binding = {
        .descriptorType = VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, .descriptorCount = 1,
        .stageFlags = VK_SHADER_STAGE_COMPUTE_BIT
    };
    VkDescriptorSetLayoutCreateInfo bindings = {
        .sType = VK_STRUCTURE_TYPE_DESCRIPTOR_SET_LAYOUT_CREATE_INFO,
        .bindingCount = 1, .pBindings = &binding
    };
    CHECK(vkCreateDescriptorSetLayout(f->device, &bindings, NULL, &f->bindings));
    VkDescriptorPoolSize size = { VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, 1 };
    VkDescriptorPoolCreateInfo pool = {
        .sType = VK_STRUCTURE_TYPE_DESCRIPTOR_POOL_CREATE_INFO,
        .maxSets = 1, .poolSizeCount = 1, .pPoolSizes = &size
    };
    CHECK(vkCreateDescriptorPool(f->device, &pool, NULL, &f->descriptors));
    VkDescriptorSetAllocateInfo alloc = {
        .sType = VK_STRUCTURE_TYPE_DESCRIPTOR_SET_ALLOCATE_INFO,
        .descriptorPool = f->descriptors, .descriptorSetCount = 1, .pSetLayouts = &f->bindings
    };
    CHECK(vkAllocateDescriptorSets(f->device, &alloc, &f->set));
    VkDescriptorBufferInfo target = { f->buffer, 0, f->size };
    VkWriteDescriptorSet write = {
        .sType = VK_STRUCTURE_TYPE_WRITE_DESCRIPTOR_SET,
        .dstSet = f->set, .descriptorCount = 1,
        .descriptorType = VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, .pBufferInfo = &target
    };
    vkUpdateDescriptorSets(f->device, 1, &write, 0, NULL);
    VkPushConstantRange range = { VK_SHADER_STAGE_COMPUTE_BIT, 0, sizeof(Parameters) };
    VkPipelineLayoutCreateInfo layout = {
        .sType = VK_STRUCTURE_TYPE_PIPELINE_LAYOUT_CREATE_INFO,
        .setLayoutCount = 1, .pSetLayouts = &f->bindings,
        .pushConstantRangeCount = 1, .pPushConstantRanges = &range
    };
    CHECK(vkCreatePipelineLayout(f->device, &layout, NULL, &f->layout));
    static const struct { const uint32_t *code; size_t bytes; } programs[] = {
        {studio, sizeof(studio)}, {terrain, sizeof(terrain)}, {mesh, sizeof(mesh)},
        {canvas, sizeof(canvas)}, {vault, sizeof(vault)}, {atrium, sizeof(atrium)}, {film, sizeof(film)}
    };
    if (mode < 0 || (size_t)mode >= sizeof(programs)/sizeof(programs[0]))
        return VK_ERROR_INITIALIZATION_FAILED;
    VkShaderModuleCreateInfo shader = {
        .sType = VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO,
        .codeSize = programs[mode].bytes,
        .pCode = programs[mode].code
    };
    CHECK(vkCreateShaderModule(f->device, &shader, NULL, &f->shader));
    VkComputePipelineCreateInfo pipeline = {
        .sType = VK_STRUCTURE_TYPE_COMPUTE_PIPELINE_CREATE_INFO,
        .layout = f->layout,
        .stage = {
            .sType = VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO,
            .stage = VK_SHADER_STAGE_COMPUTE_BIT, .module = f->shader, .pName = "main"
        }
    };
    return vkCreateComputePipelines(f->device, VK_NULL_HANDLE, 1, &pipeline, NULL, &f->pipeline);
}

int32_t strata_dispatch(uint64_t handle, uint32_t w, uint32_t h, double first, double second, double z, double yaw, double pitch, double roll, int32_t drive) {
    Frame *f = (Frame *)(uintptr_t)handle;
    if (!w || !h || f->size / 4 < (uint64_t)w * h)
        return VK_ERROR_INITIALIZATION_FAILED;
    f->output = (uint64_t)w * h * 4;
    if (!f->commands) {
        VkCommandPoolCreateInfo pool = {
            .sType = VK_STRUCTURE_TYPE_COMMAND_POOL_CREATE_INFO,
            .queueFamilyIndex = f->family
        };
        CHECK(vkCreateCommandPool(f->device, &pool, NULL, &f->commands));
        VkCommandBufferAllocateInfo alloc = {
            .sType = VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO,
            .commandPool = f->commands, .commandBufferCount = 1
        };
        CHECK(vkAllocateCommandBuffers(f->device, &alloc, &f->cmd));
        VkFenceCreateInfo fence = { .sType = VK_STRUCTURE_TYPE_FENCE_CREATE_INFO };
        CHECK(vkCreateFence(f->device, &fence, NULL, &f->fence));
    } else {
        CHECK(vkResetFences(f->device, 1, &f->fence));
        CHECK(vkResetCommandPool(f->device, f->commands, 0));
    }
    VkCommandBuffer cmd = f->cmd;
    VkCommandBufferBeginInfo begin = {
        .sType = VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO,
        .flags = VK_COMMAND_BUFFER_USAGE_ONE_TIME_SUBMIT_BIT
    };
    CHECK(vkBeginCommandBuffer(cmd, &begin));
    vkCmdBindPipeline(cmd, VK_PIPELINE_BIND_POINT_COMPUTE, f->pipeline);
    vkCmdBindDescriptorSets(cmd, VK_PIPELINE_BIND_POINT_COMPUTE, f->layout, 0, 1, &f->set, 0, NULL);
    Parameters params = { w, h, first, second, z, yaw, pitch, roll, drive, f->origin, f->paged, f->course, f->weather, {0}, f->history };
    if (f->queries) {
        vkCmdResetQueryPool(cmd, f->queries, 0, 2);
        vkCmdWriteTimestamp(cmd, VK_PIPELINE_STAGE_TOP_OF_PIPE_BIT, f->queries, 0);
    }
    if (!f->passCount) f->passes[f->passCount++] = (Dispatch){{0}, w, h};
    for (uint32_t i = 0; i < f->passCount; ++i) {
        Dispatch pass = f->passes[i];
        if (i) {
            VkMemoryBarrier memory = {
                .sType = VK_STRUCTURE_TYPE_MEMORY_BARRIER,
                .srcAccessMask = VK_ACCESS_SHADER_WRITE_BIT,
                .dstAccessMask = VK_ACCESS_SHADER_READ_BIT | VK_ACCESS_SHADER_WRITE_BIT
            };
            vkCmdPipelineBarrier(cmd, VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT,
                                 VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT, 0, 1, &memory, 0, NULL, 0, NULL);
        }
        params.kernel = pass.kernel;
        vkCmdPushConstants(cmd, f->layout, VK_SHADER_STAGE_COMPUTE_BIT, 0, sizeof(params), &params);
        vkCmdDispatch(cmd, (pass.width + 7) / 8, (pass.height + 7) / 8, 1);
    }
    f->passCount = 0;
    if (f->queries)
        vkCmdWriteTimestamp(cmd, VK_PIPELINE_STAGE_BOTTOM_OF_PIPE_BIT, f->queries, 1);
    VkMemoryBarrier barrier = {
        .sType = VK_STRUCTURE_TYPE_MEMORY_BARRIER,
        .srcAccessMask = VK_ACCESS_SHADER_WRITE_BIT, .dstAccessMask = VK_ACCESS_HOST_READ_BIT | VK_ACCESS_SHADER_READ_BIT
    };
    vkCmdPipelineBarrier(cmd, VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT, VK_PIPELINE_STAGE_HOST_BIT | VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT,
                         0, 1, &barrier, 0, NULL, 0, NULL);
    CHECK(vkEndCommandBuffer(cmd));
    VkSubmitInfo submit = {
        .sType = VK_STRUCTURE_TYPE_SUBMIT_INFO,
        .commandBufferCount = 1, .pCommandBuffers = &cmd
    };
    CHECK(vkQueueSubmit(f->queue, 1, &submit, f->fence));
    return vkWaitForFences(f->device, 1, &f->fence, VK_TRUE, UINT64_MAX);
}

int32_t strata_readback(uint64_t handle) {
    Frame *f = (Frame *)(uintptr_t)handle;
    void *bytes;
    CHECK(vkMapMemory(f->device, f->memory, 0, f->size, 0, &bytes));
    size_t written = fwrite(bytes, 1, f->output, stdout);
    vkUnmapMemory(f->device, f->memory);
    return written == f->output && fflush(stdout) == 0 ? 0 : -1;
}

void strata_close(uint64_t handle) {
    Frame *f = (Frame *)(uintptr_t)handle;
    if (!f)
        return;
    VkDevice d = f->device;
    if (d) {
        vkDeviceWaitIdle(d);
        strata_release_swapchain(d);
        for (int i = 0; i < 2; ++i) {
            vkDestroyFence(d, f->transfers[i].fence, NULL);
            vkDestroyCommandPool(d, f->transfers[i].pool, NULL);
        }
        vkDestroyFence(d, f->fence, NULL);
        vkDestroyCommandPool(d, f->commands, NULL);
        vkDestroyQueryPool(d, f->queries, NULL);
        vkDestroyPipeline(d, f->pipeline, NULL);
        vkDestroyShaderModule(d, f->shader, NULL);
        vkDestroyPipelineLayout(d, f->layout, NULL);
        vkDestroyDescriptorPool(d, f->descriptors, NULL);
        vkDestroyDescriptorSetLayout(d, f->bindings, NULL);
        vkDestroyBuffer(d, f->buffer, NULL);
        vkFreeMemory(d, f->memory, NULL);
        vkDestroyDevice(d, NULL);
    }
    free(f->archive);
    free(f);
}

int32_t strata_display_size(uint64_t handle, uint32_t *width, uint32_t *height, int32_t *order) {
    Frame *f = (Frame *)(uintptr_t)handle;
    VkResult result = strata_size(f->physical, f->device, width, height, order);
    if (result == VK_NOT_READY) return 0;
    return result == VK_SUCCESS ? 1 : -1;
}

int32_t strata_present(uint64_t handle) {
    Frame *f = (Frame *)(uintptr_t)handle;
    return strata_swap(f->device, f->queue, f->commands, f->cmd, f->buffer, f->fence);
}

extern int32_t strata_validate(uint64_t address, uint32_t length, uint32_t stride);

int32_t strata_word(uint64_t address, uint32_t index) {
    return ((const int32_t *)(uintptr_t)address)[index];
}

int32_t strata_check_buffer(uint64_t handle, uint32_t offset, uint32_t stride) {
    Frame *f = (Frame *)(uintptr_t)handle;
    if (offset >= f->size || offset % 4)
        return VK_ERROR_INITIALIZATION_FAILED;
    void *bytes;
    CHECK(vkMapMemory(f->device, f->memory, 0, f->size, 0, &bytes));
    int32_t result = strata_validate((uintptr_t)bytes + offset, (f->size - offset) / 4, stride);
    vkUnmapMemory(f->device, f->memory);
    return result;
}

uint8_t *strata_staging(uint64_t handle) {
    return (uint8_t *)((Frame *)(uintptr_t)handle)->staging;
}

void strata_origin(uint64_t handle, int32_t row) {
    Frame *f = (Frame *)(uintptr_t)handle;
    f->origin = row;
    f->paged = 1;
}

int32_t strata_transfer(uint64_t handle, uint32_t slot) {
    Frame *f = (Frame *)(uintptr_t)handle;
    const VkDeviceSize bytes = sizeof(f->staging);
    if (slot >= 72 || f->size < bytes * 72 + f->output)
        return VK_ERROR_INITIALIZATION_FAILED;
    Transfer *t = &f->transfers[f->next++ % 2];
    if (!t->pool) {
        VkCommandPoolCreateInfo pool = {
            .sType = VK_STRUCTURE_TYPE_COMMAND_POOL_CREATE_INFO,
            .flags = VK_COMMAND_POOL_CREATE_TRANSIENT_BIT,
            .queueFamilyIndex = f->family
        };
        CHECK(vkCreateCommandPool(f->device, &pool, NULL, &t->pool));
        VkCommandBufferAllocateInfo alloc = {
            .sType = VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO,
            .commandPool = t->pool, .commandBufferCount = 1
        };
        CHECK(vkAllocateCommandBuffers(f->device, &alloc, &t->cmd));
        VkFenceCreateInfo fence = { .sType = VK_STRUCTURE_TYPE_FENCE_CREATE_INFO };
        CHECK(vkCreateFence(f->device, &fence, NULL, &t->fence));
    } else {
        CHECK(vkWaitForFences(f->device, 1, &t->fence, VK_TRUE, UINT64_MAX));
        CHECK(vkResetFences(f->device, 1, &t->fence));
        CHECK(vkResetCommandPool(f->device, t->pool, 0));
    }
    VkCommandBufferBeginInfo begin = {
        .sType = VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO,
        .flags = VK_COMMAND_BUFFER_USAGE_ONE_TIME_SUBMIT_BIT
    };
    CHECK(vkBeginCommandBuffer(t->cmd, &begin));
    VkDeviceSize offset = f->size - bytes * (72 - slot);
    vkCmdUpdateBuffer(t->cmd, f->buffer, offset, bytes, f->staging);
    VkBufferMemoryBarrier barrier = {
        .sType = VK_STRUCTURE_TYPE_BUFFER_MEMORY_BARRIER,
        .srcAccessMask = VK_ACCESS_TRANSFER_WRITE_BIT,
        .dstAccessMask = VK_ACCESS_SHADER_READ_BIT,
        .srcQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED,
        .dstQueueFamilyIndex = VK_QUEUE_FAMILY_IGNORED,
        .buffer = f->buffer, .offset = offset, .size = bytes
    };
    vkCmdPipelineBarrier(t->cmd, VK_PIPELINE_STAGE_TRANSFER_BIT, VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT,
                         0, 0, NULL, 1, &barrier, 0, NULL);
    CHECK(vkEndCommandBuffer(t->cmd));
    VkSubmitInfo submit = {
        .sType = VK_STRUCTURE_TYPE_SUBMIT_INFO,
        .commandBufferCount = 1, .pCommandBuffers = &t->cmd
    };
    return vkQueueSubmit(f->queue, 1, &submit, t->fence);
}

void strata_course(uint64_t handle, double x, double y, double z, int32_t state, int32_t gates, int32_t ticks) {
    Frame *f = (Frame *)(uintptr_t)handle;
    f->course = (Course){ x, y, z, state, gates, ticks };
}

extern int32_t strata_instances(uint64_t destination, uint64_t geometry, double phase);

void strata_store_float(uint64_t destination, uint32_t index, double value) {
    ((float *)(uintptr_t)destination)[index] = (float)value;
}

int32_t strata_refit(uint64_t handle, uint32_t offset, double phase) {
    Frame *f = (Frame *)(uintptr_t)handle;
    if (offset % 4 || offset < 560 || (uint64_t)offset + 24 > f->size)
        return VK_ERROR_INITIALIZATION_FAILED;
    void *bytes;
    CHECK(vkMapMemory(f->device, f->memory, 0, f->size, 0, &bytes));
    uintptr_t geometry = (uintptr_t)bytes + offset;
    int32_t result = strata_instances(geometry - 560, geometry, phase);
    vkUnmapMemory(f->device, f->memory);
    return result;
}

void strata_weather(uint64_t handle, double x, double y, double z, double rain, double wet, double time) {
    Frame *f = (Frame *)(uintptr_t)handle;
    f->weather = (Weather){x, y, z, rain, wet, time};
}

int32_t strata_map_canvas(uint64_t handle, uint64_t *address) {
    Frame *f = (Frame *)(uintptr_t)handle;
    if (f->size < 2048) return VK_ERROR_INITIALIZATION_FAILED;
    void *bytes;
    CHECK(vkMapMemory(f->device, f->memory, 0, f->size, 0, &bytes));
    *address = (uintptr_t)bytes + f->size - 2048;
    return 0;
}

void strata_unmap_canvas(uint64_t handle) {
    Frame *f = (Frame *)(uintptr_t)handle;
    vkUnmapMemory(f->device, f->memory);
}

int32_t strata_archive(uint64_t handle, uint32_t bytes, uint64_t *address) {
    Frame *f = (Frame *)(uintptr_t)handle;
    if (f->archive || !bytes || bytes % 4) return -1;
    f->archive = malloc(bytes);
    if (!f->archive || fread(f->archive, 1, bytes, stdin) != bytes || ferror(stdin)) return -1;
    *address = (uintptr_t)f->archive;
    return 0;
}

int32_t strata_map_words(uint64_t handle, uint32_t offset, uint64_t *address) {
    Frame *f = (Frame *)(uintptr_t)handle;
    if (offset >= f->size || offset % 4) return -1;
    void *base;
    CHECK(vkMapMemory(f->device, f->memory, 0, f->size, 0, &base));
    *address = (uintptr_t)base + offset;
    return 0;
}

void strata_copy_words(uint64_t dest, uint32_t at, uint64_t src, uint32_t from, uint32_t count) {
    memcpy((uint32_t *)(uintptr_t)dest + at, (const uint32_t *)(uintptr_t)src + from, count * sizeof(uint32_t));
}

void strata_store_word(uint64_t dest, uint32_t index, uint32_t value) {
    ((uint32_t *)(uintptr_t)dest)[index] = value;
}
