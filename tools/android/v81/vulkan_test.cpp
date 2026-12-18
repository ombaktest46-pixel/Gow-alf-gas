// Integration test for the actual retirement container against a Vulkan 1.2 timeline.
// A host-signalled gate holds a clear in flight until premature recycling is tested.
#include "policy81.h"
#include <vulkan/vulkan.h>
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <memory>
#include <vector>

static void check(VkResult result) {
    if (result != VK_SUCCESS) {
        std::fprintf(stderr,"Vulkan test failed with %d\n", int(result));
        std::abort();
    }
}
struct Allocation {
    VkDevice device;
    VkImage image;
    VkDeviceMemory memory;
    ~Allocation() {
        vkDestroyImage(device,image,nullptr);
        vkFreeMemory(device,memory,nullptr);
    }
};
struct Item {
    std::unique_ptr<Allocation> allocation;
    VkDeviceSize size_bytes{};
    explicit operator bool() const { return bool(allocation); }
};

#include "../no_msaa/stencil_test.h"
int main() {
    VkApplicationInfo app{VK_STRUCTURE_TYPE_APPLICATION_INFO};
    app.apiVersion=VK_API_VERSION_1_2;
    VkInstanceCreateInfo ic{VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO};
    ic.pApplicationInfo=&app;
    VkInstance instance;
    check(vkCreateInstance(&ic,nullptr,&instance));
    uint32_t count{};
    check(vkEnumeratePhysicalDevices(instance,&count,nullptr));
    assert(count);
    std::vector<VkPhysicalDevice> devices(count);
    check(vkEnumeratePhysicalDevices(instance,&count,devices.data()));
    const auto gpu=devices.front();
    VkPhysicalDeviceProperties props;
    vkGetPhysicalDeviceProperties(gpu,&props);
    std::printf("Testing %s\n",props.deviceName);
    vkGetPhysicalDeviceQueueFamilyProperties(gpu,&count,nullptr);
    std::vector<VkQueueFamilyProperties> families(count);
    vkGetPhysicalDeviceQueueFamilyProperties(gpu,&count,families.data());
    uint32_t family=0;
    while (family<count && !(families[family].queueFlags&VK_QUEUE_GRAPHICS_BIT)) ++family;
    assert(family<count);
    float priority=1;
    VkDeviceQueueCreateInfo qc{VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO};
    qc.queueFamilyIndex=family; qc.queueCount=1; qc.pQueuePriorities=&priority;
    VkPhysicalDeviceTimelineSemaphoreFeatures features{VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_TIMELINE_SEMAPHORE_FEATURES};
    features.timelineSemaphore=VK_TRUE;
    VkDeviceCreateInfo dc{VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO};
    dc.pNext=&features; dc.queueCreateInfoCount=1; dc.pQueueCreateInfos=&qc;
    VkDevice device;
    check(vkCreateDevice(gpu,&dc,nullptr,&device));
    VkQueue queue;
    vkGetDeviceQueue(device,family,0,&queue);

    Item item{std::make_unique<Allocation>()};
    auto& a=*item.allocation;
    a.device=device;
    VkImageCreateInfo image{VK_STRUCTURE_TYPE_IMAGE_CREATE_INFO};
    image.imageType=VK_IMAGE_TYPE_2D; image.format=VK_FORMAT_R8G8B8A8_UNORM;
    image.extent={64,64,1}; image.mipLevels=1; image.arrayLayers=2;
    image.samples=VK_SAMPLE_COUNT_1_BIT; image.usage=VK_IMAGE_USAGE_TRANSFER_DST_BIT;
    check(vkCreateImage(device,&image,nullptr,&a.image));
    VkMemoryRequirements req;
    vkGetImageMemoryRequirements(device,a.image,&req);
    VkMemoryAllocateInfo mi{VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO};
    mi.allocationSize=item.size_bytes=req.size;
    assert(req.memoryTypeBits);
    mi.memoryTypeIndex=__builtin_ctz(req.memoryTypeBits);
    check(vkAllocateMemory(device,&mi,nullptr,&a.memory));
    check(vkBindImageMemory(device,a.image,a.memory,0));

    VkCommandPoolCreateInfo pc{VK_STRUCTURE_TYPE_COMMAND_POOL_CREATE_INFO};
    pc.queueFamilyIndex=family;
    VkCommandPool commands;
    check(vkCreateCommandPool(device,&pc,nullptr,&commands));
    VkCommandBufferAllocateInfo ai{VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO};
    ai.commandPool=commands; ai.commandBufferCount=1;
    VkCommandBuffer cmd;
    check(vkAllocateCommandBuffers(device,&ai,&cmd));
    VkCommandBufferBeginInfo begin{VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO};
    check(vkBeginCommandBuffer(cmd,&begin));
    VkImageMemoryBarrier barrier{VK_STRUCTURE_TYPE_IMAGE_MEMORY_BARRIER};
    barrier.image=a.image;
    barrier.srcQueueFamilyIndex=barrier.dstQueueFamilyIndex=VK_QUEUE_FAMILY_IGNORED;
    barrier.newLayout=VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL;
    barrier.dstAccessMask=VK_ACCESS_TRANSFER_WRITE_BIT;
    barrier.subresourceRange={VK_IMAGE_ASPECT_COLOR_BIT,0,1,0,2};
    vkCmdPipelineBarrier(cmd,VK_PIPELINE_STAGE_TOP_OF_PIPE_BIT,VK_PIPELINE_STAGE_TRANSFER_BIT,
                         0,0,nullptr,0,nullptr,1,&barrier);
    VkClearColorValue black{};
    vkCmdClearColorImage(cmd,a.image,barrier.newLayout,&black,1,&barrier.subresourceRange);
    check(vkEndCommandBuffer(cmd));

    VkSemaphoreTypeCreateInfo type{VK_STRUCTURE_TYPE_SEMAPHORE_TYPE_CREATE_INFO};
    type.semaphoreType=VK_SEMAPHORE_TYPE_TIMELINE;
    VkSemaphoreCreateInfo info{VK_STRUCTURE_TYPE_SEMAPHORE_CREATE_INFO};
    info.pNext=&type;
    VkSemaphore gate,done;
    check(vkCreateSemaphore(device,&info,nullptr,&gate));
    check(vkCreateSemaphore(device,&info,nullptr,&done));
    uint64_t tick=1,known=0;
    VkTimelineSemaphoreSubmitInfo timeline{VK_STRUCTURE_TYPE_TIMELINE_SEMAPHORE_SUBMIT_INFO};
    timeline.waitSemaphoreValueCount=timeline.signalSemaphoreValueCount=1;
    timeline.pWaitSemaphoreValues=timeline.pSignalSemaphoreValues=&tick;
    VkPipelineStageFlags stage=VK_PIPELINE_STAGE_ALL_COMMANDS_BIT;
    VkSubmitInfo submit{VK_STRUCTURE_TYPE_SUBMIT_INFO};
    submit.pNext=&timeline; submit.commandBufferCount=1; submit.pCommandBuffers=&cmd;
    submit.waitSemaphoreCount=submit.signalSemaphoreCount=1;
    submit.pWaitSemaphores=&gate; submit.pWaitDstStageMask=&stage; submit.pSignalSemaphores=&done;
    check(vkQueueSubmit(queue,1,&submit,VK_NULL_HANDLE));
    alf81::Retired<Item,2> retired;
    check(vkGetSemaphoreCounterValue(device,done,&known));
    assert(!retired.put(item,req.size,tick,known) && item);
    VkSemaphoreSignalInfo signal{VK_STRUCTURE_TYPE_SEMAPHORE_SIGNAL_INFO};
    signal.semaphore=gate; signal.value=tick;
    check(vkSignalSemaphore(device,&signal));
    VkSemaphoreWaitInfo wait{VK_STRUCTURE_TYPE_SEMAPHORE_WAIT_INFO};
    wait.semaphoreCount=1; wait.pSemaphores=&done; wait.pValues=&tick;
    check(vkWaitSemaphores(device,&wait,5000000000ULL));
    check(vkGetSemaphoreCounterValue(device,done,&known));
    assert(retired.put(item,req.size,tick,known) && !item);
    assert(retired.take(item,[&](auto& e){return e.allocation->image==barrier.image;}));
    check(vkQueueWaitIdle(queue));
    testStencil(gpu,device,queue,commands);
    vkDestroyCommandPool(device,commands,nullptr);
    item.allocation.reset();
    vkDestroySemaphore(device,gate,nullptr);
    vkDestroySemaphore(device,done,nullptr);
    vkDestroyDevice(device,nullptr);
    vkDestroyInstance(instance,nullptr);
}
