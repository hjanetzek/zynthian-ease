# QEMU on Linux

<span class="status experimental">experimental</span>

Try zynthian with the Qt UI on a Linux PC without any music hardware: a virtual machine runs
the same Nura system as the devices (see [Nura images and packages](nura.md)), with the kiosk
session, PipeWire, the packaged engines and LV2 plugins and webconf. The zynthian screen opens
in a window on your desktop; mouse and keyboard work as touch and keys, sound goes to your
desktop's audio.

The image is nura-builds' newest build (release `zynthian-latest`): the one of the current
[release](../releases.md) or, after later pushes to zynthian-ui's `main`, a newer one. <!-- ease:current-release -->
The Releases page lists its image's sha256.

This page covers **x86-64 hosts with Debian 13, Ubuntu 26.04 or Arch Linux** (and distributions based on
them). Windows, macOS and ARM hosts come later.

!!! note "What was tested"
    The automatically built images of 2026-12-13 were booted on an Arch Linux host (QEMU 11.1),
    both ways: with `run_qemu.sh` (the `.img.zst` and the qcow2) and with Way 2's plain command
    line as written here (the qcow2 and its overlay). Checked: login with `raspberry` and SSH,
    the Qt UI in the window, webconf and its websocket bridge, sound through virtio-sound and
    PipeWire, OpenGL through virgl, and the window without OpenGL (the Qt UI renders with Mesa's
    llvmpipe in the guest). Still *unverified*: the Debian/Ubuntu package lists (checked on the
    package sites, not installed on those systems).

## What you need

- An **x86-64 PC with hardware virtualization** (Intel VT-x or AMD-V, on in the firmware setup)
  and **KVM access**: `ls -l /dev/kvm` must be read- and writable for you. On Debian and Ubuntu
  that means the group `kvm`:

    ```sh
    sudo usermod -aG kvm $USER     # then log out and in again
    ```

    (Arch: `/dev/kvm` is usually open to everyone already.) Without KVM, QEMU emulates the CPU:
    too slow to use.

- A graphics driver with OpenGL (Mesa: Intel, AMD, nouveau). The VM draws through your GPU
  (virgl); without it, see [Limits](#limits).
- 4 GB of memory for the VM and about 10 GB of disk space.
- **QEMU** with its GTK window and OpenGL modules, **OVMF** (UEFI firmware: the image boots with
  UEFI only), **zstd**, and git and curl for the script.

### Packages

=== "Debian 13"

    ```sh
    sudo apt install qemu-system-x86 qemu-system-gui qemu-system-modules-opengl qemu-utils ovmf zstd git curl
    ```

    Debian 13 (trixie) has QEMU 10.0. The firmware is then `/usr/share/ovmf/OVMF.fd`.

=== "Ubuntu 26.04"

    ```sh
    sudo apt install qemu-system-x86 qemu-system-gui qemu-system-modules-opengl qemu-utils ovmf-generic zstd git curl
    ```

    Ubuntu 26.04 LTS has QEMU 10.2. The firmware is in `ovmf-generic` there (the `ovmf` package
    itself holds only its docs): `/usr/share/ovmf/OVMF.fd`.

=== "Arch Linux"

    ```sh
    sudo pacman -S qemu-desktop edk2-ovmf zstd git curl
    ```

    `qemu-desktop` brings the GTK window, the OpenGL display modules, PipeWire audio and
    `qemu-img`. The firmware is then `/usr/share/edk2/x64/OVMF.4m.fd`.


The package contents were checked on packages.debian.org and packages.ubuntu.com (not installed
on those systems): the GTK window and the PipeWire and PulseAudio sound outputs are in
`qemu-system-gui`, the OpenGL (virgl) parts in `qemu-system-modules-opengl`.

??? note "Older releases"
    Ubuntu 24.04 (QEMU 8.2): as Ubuntu 26.04, with `ovmf` instead of `ovmf-generic`.
    Debian 12 (QEMU 7.2): leave out `qemu-system-modules-opengl` (its OpenGL parts are in
    `qemu-system-gui` and `qemu-system-common` there); it has no virtio-sound (use `-A hda`
    below) and no PipeWire output (`run_qemu.sh` then uses the PulseAudio one, which
    `pipewire-pulse` serves on a PipeWire desktop).

## Way 1: with `run_qemu.sh`

zynthian-ui's `tools/run_qemu.sh` downloads the newest image, unpacks it once and starts it with
the right settings; it checks your QEMU's modules, OpenGL and KVM first and names what is
missing.

```sh
git clone --depth 1 -b main https://github.com/hjanetzek/zynthian-ui
cd zynthian-ui
tools/run_qemu.sh -R 1280x800
```

The first start downloads about 1.5 GB (`zynthian-qemu-amd64.img.zst`) into
`~/.cache/nura-builds` and unpacks it to an 8 GB disk there (sparse: it takes less). Later
starts boot the same disk, with your changes. The terminal shows the VM's serial console and the
ports:

```text
ssh:     ssh -p 2222 user@localhost ...
webconf: http://localhost:8080
```

Useful options (`tools/run_qemu.sh -h` lists all):

| Option | |
|---|---|
| `-R WxH` | the screen size, default `800x480` (the V5 kit's display), e.g. `1280x800`, `1024x600` |
| `-A hda` | an emulated Intel HDA sound card instead of virtio-sound (QEMU older than 8.2); `-A none` no sound |
| `-n` | no OpenGL on the host: the guest renders in software (Mesa llvmpipe; usable, more CPU load) |
| `-u` | download a newer image and start from it (discards the VM's changes) |
| `-r` | start again from a fresh copy of the downloaded image |
| `-p PORT`, `-w PORT` | other host ports for SSH and webconf (default 2222 and 8080, or the next free one) |

Closing the window stops the VM (better: shut zynthian down from its menu, or
`ssh -p 2222 user@localhost sudo poweroff`).

## Way 2: plain QEMU

The same VM with QEMU alone. Download the qcow2 disk (about 1.8 GB, an 8 GB disk inside;
QEMU 5.1 or newer):

```sh
curl -LO https://github.com/hjanetzek/nura-builds/releases/download/zynthian-latest/zynthian-qemu-amd64.qcow2
qemu-img create -f qcow2 -b zynthian-qemu-amd64.qcow2 -F qcow2 zynthian-vm.qcow2
```

The second line makes an overlay: the VM writes into `zynthian-vm.qcow2`, the download stays
untouched (delete the overlay to start fresh). The overlay also boots with `run_qemu.sh
zynthian-vm.qcow2` (the script's settings, its free-port search). Instead of the qcow2 you can
take the raw image, which `run_qemu.sh` uses:

```sh
curl -LO https://github.com/hjanetzek/nura-builds/releases/download/zynthian-latest/zynthian-qemu-amd64.img.zst
zstd -d zynthian-qemu-amd64.img.zst && truncate -s 8G zynthian-qemu-amd64.img
# then below: file=zynthian-qemu-amd64.img,format=raw (instead of the qcow2 overlay)
```

Start it (the arguments `run_qemu.sh` uses):

```sh
OVMF=/usr/share/ovmf/OVMF.fd              # Arch: /usr/share/edk2/x64/OVMF.4m.fd
qemu-system-x86_64 -nodefaults -machine q35 -enable-kvm -cpu host -smp 4 -m 4G \
  -drive if=pflash,format=raw,readonly=on,file=$OVMF \
  -drive file=zynthian-vm.qcow2,format=qcow2,if=none,id=disk,discard=unmap \
  -device virtio-blk-pci,drive=disk,bootindex=0 \
  -device virtio-tablet-pci -device virtio-keyboard-pci \
  -netdev user,id=net,hostfwd=tcp:127.0.0.1:2222-:22,hostfwd=tcp:127.0.0.1:8080-:8080 \
  -device virtio-net-pci,netdev=net,romfile= \
  -fw_cfg name=opt/org.tianocore/IPv4PXESupport,string=n \
  -fw_cfg name=opt/org.tianocore/IPv6PXESupport,string=n \
  -smbios type=1,sku=nura-screen=1280x800 \
  -device virtio-vga-gl,xres=1280,yres=800 -display gtk,gl=on,show-cursor=on \
  -audiodev pipewire,id=snd -device virtio-sound-pci,audiodev=snd \
  -serial mon:stdio
```

- **Screen size**: the zynthian session reads it from `-smbios type=1,sku=nura-screen=WxH`; keep
  `xres`/`yres` the same.
- **No OpenGL** on the host: `-device virtio-vga,xres=1280,yres=800 -display gtk,show-cursor=on`
  (the guest renders in software with Mesa's llvmpipe; the Qt UI works, with more CPU load).
- **Sound**: QEMU older than 8.2: `-device intel-hda -device hda-duplex,audiodev=snd` instead of
  `virtio-sound-pci`; QEMU older than 8.1 (or no PipeWire): `-audiodev pa,id=snd`. No sound:
  leave out both lines.
- The ports listen on your own machine only (`127.0.0.1`). If 2222 or 8080 is taken on your
  machine, QEMU stops with `Could not set up host forwarding rule`: change the first number of
  that `hostfwd` (e.g. `hostfwd=tcp:127.0.0.1:8081-:8080`, then webconf is
  <http://localhost:8081>). `run_qemu.sh` picks the next free port itself.
- `-serial mon:stdio` puts the console in the terminal (`Ctrl-A x` quits QEMU, `Ctrl-A c`
  switches to QEMU's monitor and back).

## First steps

- The zynthian UI starts in the window by itself (about a minute at the first boot, which
  grows the disk). Click and drag for touch; `Ctrl+Alt+G` releases the mouse.
- **Login**: user `user`, password `raspberry` (the image of 2026-11-08 has
  `147147`). The VM's name is `nura-zynthian`.
- **webconf**: <http://localhost:8080> (port 8080 in the VM, not 80).
- **SSH**: `ssh -p 2222 user@localhost`.
- **Remote control over the websocket** (CUIAs, the screen state): through webconf's bridge,
  `ws://localhost:8080/zynws`. The UI's own websocket (port 8370) listens inside the VM only.

## The newest state

The image has the `zynthian-ui` package (zynthian-ui's `main`). The work in progress of its
`testing` branch is the package `zynthian-ui-testing`; in the VM (SSH or the console):

```sh
sudo apk update && sudo apk add zynthian-ui-testing && sudo systemctl restart tinydm
```

Back: `sudo apk del zynthian-ui-testing && sudo apk add zynthian-ui`, then restart the session the
same way. More: [Nura: the newest state](nura.md#the-newest-state-zynthian-ui-testing).

## Limits

- **Audio latency**: the sound goes through QEMU and your desktop's audio server; expect more
  latency and occasional crackles than on a device. Fine for trying things, not for playing live.
- **OpenGL**: virgl needs Mesa's drivers on the host; with NVIDIA's own driver the GL window may
  not work (*unverified*): try `-n`.
- **MIDI controllers**: `run_qemu.sh -U VID:PID` passes a USB device through (needs write access
  to its `/dev/bus/usb` node); without it the VM has no MIDI hardware.
- Performance numbers from the VM are not those of a device.

## More

- [Nura images and packages](nura.md): the same system on devices.
- zynthian-ui's [qemu-testing.md](https://github.com/hjanetzek/zynthian-ui/blob/main/docs/qemu-testing.md)
  and [QEMU and the base VM](../developers/vms.md): test VMs for development.
