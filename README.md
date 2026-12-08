# Sony kernels 6.6+ with KernelSU and SUSFS 

[![LineageOS](https://img.shields.io/badge/LineageOS-24.0+-green?logo=lineageos)](https://wiki.lineageos.org/devices/#sony)
[![SukiSU-Nova](https://img.shields.io/badge/SukiSU-Nova-green?logo=data:image/png;base64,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)](https://sukisu.org)
[![SUSFS](https://img.shields.io/badge/SUSFS-2.0.0+-orange?logo=gitlab)](https://gitlab.com/simonpunk/susfs4ksu)
[![License](https://img.shields.io/github/license/Nitorac/Sony_KernelSU_SUSFS?logo=gnu)](/LICENSE)

> [!CAUTION]
> This kernel is provided as-is without any warranty. Use at your own risk. Always backup your data before flashing custom kernels.

> [!NOTE]
> For now, this is a WIP project for myself
>
> It will target one device (pdx257) with only SukiSU Nova
> 
> You can ask for a different kernel but don't except any deadline and I probably won't be able to test it

## Supported devices

- Sony Xperia 10 VII (pdx257)

## Features

- SukiSU Nova with KPM support
- SUSFS

## Installation

> [!WARNING]
> Make sure you have a backup of your `boot.img` or a properly setup A/B partitions
> You could be stuck in a bootloop or softbrick your phone !

- Reboot your phone in the **recovery mode** _(the LineageOS logo must appear)_
- Select `Apply update`
- Select `Apply from ADB`
- Open a terminal where the downloaded kernel zip is
- Type `adb -d device sideload <kernel.zip>` with `<kernel.zip>` the filename of the downloaded kernel
- **Signature verification failed** message will appear, it's safe to ignore _(I don't have LineageOS keys to sign the generated kernels)_
- Reboot to system and hope that it works
- Once booted, check that root is working your root manager, with KPM support and SUSFS
- Enjoy !

## Special Thanks and credits

This wouldn't be possible without these people amazing work and projects:
 - [**LineageOS**](https://lineageos.org) - LineageOS Team
 - [**Xperia Open Devices**](https://opendevices.sony.net) - Sony
 - [**GKI_KernelSU_SUSFS**](https://github.com/WildKernels/GKI_KernelSU_SUSFS) - [WildKernels](https://wildkernels.dev)
 - [**SukiSU Nova**](https://sukisu.org) - [ShirkNeko](https://afdian.com/a/shirkneko)
 - [**SUSFS**](https://gitlab.com/simonpunk/susfs4ksu) - [simonpunk](https://gitlab.com/simonpunk)
 - [**SukiSU KernelPatch**](https://git.zako.shirkneko.top:20004/shirkneko/SukiSU_KernelPatch_patch) - [ShirkNeko](https://afdian.com/a/shirkneko)