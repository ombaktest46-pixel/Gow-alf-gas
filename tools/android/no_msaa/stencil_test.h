// Exercise the EXP4.1 aspect transfer on a real Vulkan queue. A stencil
// view cannot be bound as a normalized floating point texture directly.
static void testStencil(VkPhysicalDevice gpu, VkDevice device, VkQueue queue,
                        VkCommandPool commands) {
    constexpr unsigned w=640,h=360,n=w*h;
    auto make=[&](Allocation& a,VkFormat fmt,VkImageUsageFlags usage) {
        a.device=device;
        VkImageCreateInfo ci{VK_STRUCTURE_TYPE_IMAGE_CREATE_INFO};
        ci.imageType=VK_IMAGE_TYPE_2D;
        ci.format=fmt;
        ci.extent={w,h,1};
        ci.mipLevels=ci.arrayLayers=1;
        ci.samples=VK_SAMPLE_COUNT_1_BIT;
        ci.usage=usage|VK_IMAGE_USAGE_TRANSFER_SRC_BIT|VK_IMAGE_USAGE_TRANSFER_DST_BIT;
        check(vkCreateImage(device,&ci,nullptr,&a.image));
        VkMemoryRequirements req;
        vkGetImageMemoryRequirements(device,a.image,&req);
        VkMemoryAllocateInfo mi{VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO};
        mi.allocationSize=req.size;
        mi.memoryTypeIndex=__builtin_ctz(req.memoryTypeBits);
        check(vkAllocateMemory(device,&mi,nullptr,&a.memory));
        check(vkBindImageMemory(device,a.image,a.memory,0));
    };
    Allocation depth{},color{};
    make(depth,VK_FORMAT_D32_SFLOAT_S8_UINT,VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT);
    make(color,VK_FORMAT_R8_UNORM,VK_IMAGE_USAGE_SAMPLED_BIT);
    VkImageViewCreateInfo vc{VK_STRUCTURE_TYPE_IMAGE_VIEW_CREATE_INFO};
    vc.image=color.image;
    vc.viewType=VK_IMAGE_VIEW_TYPE_2D;
    vc.format=VK_FORMAT_R8_UNORM;
    vc.subresourceRange={VK_IMAGE_ASPECT_COLOR_BIT,0,1,0,1};
    VkImageView view;
    check(vkCreateImageView(device,&vc,nullptr,&view));
    VkBufferCreateInfo bc{VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO};
    bc.size=3*n;
    bc.usage=VK_BUFFER_USAGE_TRANSFER_SRC_BIT|VK_BUFFER_USAGE_TRANSFER_DST_BIT;
    VkBuffer buffer;
    check(vkCreateBuffer(device,&bc,nullptr,&buffer));
    VkMemoryRequirements req;
    vkGetBufferMemoryRequirements(device,buffer,&req);
    VkPhysicalDeviceMemoryProperties props;
    vkGetPhysicalDeviceMemoryProperties(gpu,&props);
    VkMemoryAllocateInfo mi{VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO};
    mi.allocationSize=req.size;
    const unsigned flags=VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT|VK_MEMORY_PROPERTY_HOST_COHERENT_BIT;
    while (mi.memoryTypeIndex<props.memoryTypeCount &&
           (!(req.memoryTypeBits&(1u<<mi.memoryTypeIndex)) ||
            (props.memoryTypes[mi.memoryTypeIndex].propertyFlags&flags)!=flags)) ++mi.memoryTypeIndex;
    assert(mi.memoryTypeIndex<props.memoryTypeCount);
    VkDeviceMemory mem;
    check(vkAllocateMemory(device,&mi,nullptr,&mem));
    check(vkBindBufferMemory(device,buffer,mem,0));
    void* mapped;
    check(vkMapMemory(device,mem,0,3*n,0,&mapped));
    auto* data=static_cast<unsigned char*>(mapped);
    for (unsigned i=0;i<n;++i) data[i]=(i*17+i/w)%256;
    VkCommandBufferAllocateInfo ai{VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO};
    ai.commandPool=commands;
    ai.commandBufferCount=1;
    VkCommandBuffer cmd;
    check(vkAllocateCommandBuffers(device,&ai,&cmd));
    VkCommandBufferBeginInfo begin{VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO};
    check(vkBeginCommandBuffer(cmd,&begin));
    auto transfer=[&](VkImage image, VkImageAspectFlags aspect,unsigned offset) {
        VkImageMemoryBarrier b{VK_STRUCTURE_TYPE_IMAGE_MEMORY_BARRIER};
        b.image=image;
        b.srcQueueFamilyIndex=b.dstQueueFamilyIndex=VK_QUEUE_FAMILY_IGNORED;
        b.newLayout=VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL;
        b.dstAccessMask=VK_ACCESS_TRANSFER_WRITE_BIT;
        b.subresourceRange={aspect,0,1,0,1};
        if (aspect==VK_IMAGE_ASPECT_STENCIL_BIT) b.subresourceRange.aspectMask|=VK_IMAGE_ASPECT_DEPTH_BIT;
        vkCmdPipelineBarrier(cmd,VK_PIPELINE_STAGE_TOP_OF_PIPE_BIT,VK_PIPELINE_STAGE_TRANSFER_BIT,
                             0,0,nullptr,0,nullptr,1,&b);
        VkBufferImageCopy copy{};
        copy.bufferOffset=offset;
        copy.imageSubresource={aspect,0,0,1};
        copy.imageExtent={w,h,1};
        vkCmdCopyBufferToImage(cmd,buffer,image,b.newLayout,1,&copy);
        b.oldLayout=b.newLayout;
        b.newLayout=VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL;
        b.srcAccessMask=VK_ACCESS_TRANSFER_WRITE_BIT;
        b.dstAccessMask=VK_ACCESS_TRANSFER_READ_BIT;
        vkCmdPipelineBarrier(cmd,VK_PIPELINE_STAGE_TRANSFER_BIT,VK_PIPELINE_STAGE_TRANSFER_BIT,
                             0,0,nullptr,0,nullptr,1,&b);
        copy.bufferOffset+=n;
        vkCmdCopyImageToBuffer(cmd,image,b.newLayout,buffer,1,&copy);
        VkMemoryBarrier m{VK_STRUCTURE_TYPE_MEMORY_BARRIER};
        m.srcAccessMask=VK_ACCESS_TRANSFER_WRITE_BIT;
        m.dstAccessMask=offset?VK_ACCESS_HOST_READ_BIT:VK_ACCESS_TRANSFER_READ_BIT;
        vkCmdPipelineBarrier(cmd,VK_PIPELINE_STAGE_TRANSFER_BIT,
                             offset?VK_PIPELINE_STAGE_HOST_BIT:VK_PIPELINE_STAGE_TRANSFER_BIT,
                             0,1,&m,0,nullptr,0,nullptr);
    };
    transfer(depth.image,VK_IMAGE_ASPECT_STENCIL_BIT,0);
    transfer(color.image,VK_IMAGE_ASPECT_COLOR_BIT,n);
    check(vkEndCommandBuffer(cmd));
    VkSubmitInfo submit{VK_STRUCTURE_TYPE_SUBMIT_INFO};
    submit.commandBufferCount=1;
    submit.pCommandBuffers=&cmd;
    check(vkQueueSubmit(queue,1,&submit,VK_NULL_HANDLE));
    check(vkQueueWaitIdle(queue));
    for (unsigned i=0;i<n;++i) assert(data[i]==data[2*n+i]);
    std::printf("ALF41 S8 to R8_UNORM matched %u bytes\n",n);
    vkUnmapMemory(device,mem);
    vkFreeCommandBuffers(device,commands,1,&cmd);
    vkDestroyImageView(device,view,nullptr);
    vkDestroyBuffer(device,buffer,nullptr);
    vkFreeMemory(device,mem,nullptr);
}
