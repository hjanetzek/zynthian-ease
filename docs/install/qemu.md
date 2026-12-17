# QEMU on Linux

<span class="status experimental">experimental</span>

Try zynthian with the Qt UI on a Linux PC without any music hardware: a virtual machine runs
zynthian on Arch Linux with the packages of the [Arch Linux repository](arch.md): the kiosk
session (zynthian full-screen), PipeWire, the engines and LV2 plugins of zynthian's default
engines and factory snapshots, and webconf. The zynthian screen opens in a window on your
desktop; mouse and keyboard work as touch and keys, sound goes to your desktop's audio.

The image is `zynthian-arch-amd64.qcow2` from arch-builds' release `zynthian-latest`, rebuilt
weekly and after each zynthian-ui release from the repository's packages at that moment.
<!-- ease:current-release -->
The Nura image for QEMU (the system of the devices) is still built: see
[Nura images and packages](nura.md) and [The Nura image](#the-nura-image) below.

This page covers **x86-64 hosts with Debian 13, Ubuntu 26.04 or Arch Linux** (and distributions based on
them). Windows, macOS and ARM hosts come later.

!!! note "What was tested"
    The image of 2026-12-15 on an Arch Linux host (QEMU 11.1) with `run_qemu.sh`: download and
    sha256 check, the boot, SSH and webconf with `raspberry`, webconf's websocket bridge, the Qt UI
    (headless and in the window). Way 2's command line comes from the image's own documentation and
    was tested by its build there. Still *unverified*: the Debian/Ubuntu package lists (checked on
    the package sites, not installed on those systems).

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
- 4 GB of memory for the VM and about 6 GB of disk space.
- **QEMU** 5.1 or newer with its GTK window and OpenGL modules, **OVMF** (UEFI firmware: the
  image boots with UEFI only), and git and curl for the script.

### Packages

=== "Debian 13"

    ```sh
    sudo apt install qemu-system-x86 qemu-system-gui qemu-system-modules-opengl qemu-utils ovmf git curl
    ```

    Debian 13 (trixie) has QEMU 10.0. The firmware is then `/usr/share/ovmf/OVMF.fd`.

=== "Ubuntu 26.04"

    ```sh
    sudo apt install qemu-system-x86 qemu-system-gui qemu-system-modules-opengl qemu-utils ovmf-generic git curl
    ```

    Ubuntu 26.04 LTS has QEMU 10.2. The firmware is in `ovmf-generic` there (the `ovmf` package
    itself holds only its docs): `/usr/share/ovmf/OVMF.fd`.

=== "Arch Linux"

    ```sh
    sudo pacman -S qemu-desktop edk2-ovmf git curl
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

zynthian-ui's `tools/run_qemu.sh` downloads the newest image, checks its sha256 and starts it
with the right settings; it checks your QEMU's modules, OVMF, OpenGL and KVM first and names what
is missing.

```sh
git clone --depth 1 -b main https://github.com/hjanetzek/zynthian-ui
cd zynthian-ui
tools/run_qemu.sh -R 1280x800
```

The first start downloads about 1.8 GB (`zynthian-arch-amd64.qcow2`) into `~/.cache/arch-builds`
and copies it to `disk.qcow2` there, the VM's disk; the download stays as it is. Later starts
boot the same disk, with your changes. The terminal shows the VM's serial console and the ports:

```text
ssh:     ssh -p 2222 user@localhost ...
webconf: http://localhost:8080 ...
```

The zynthian screen takes the `-R` size. To fix a size inside the VM instead, set
`ZYNTHIAN_OUTPUT_MODE=WxH` in `/etc/default/zynthian` and restart the session
(`sudo systemctl restart greetd`).

Useful options (`tools/run_qemu.sh -h` lists all):

| Option | |
|---|---|
| `-R WxH` | the screen size, default `800x480` (the V5 kit's display), e.g. `1280x800`, `1024x600` |
| `-A hda` | an emulated Intel HDA sound card instead of virtio-sound (QEMU older than 8.2); `-A none` no sound |
| `-n` | no OpenGL on the host: the guest renders in software (Mesa llvmpipe; usable, more CPU load) |
| `-s 16G` | a bigger disk (the VM grows its root file system at the next boot) |
| `-u` | download a newer image and start from it (discards the VM's changes) |
| `-r` | start again from a fresh copy of the downloaded image |
| `-p PORT`, `-w PORT` | other host ports for SSH and webconf (default 2222 and 8080, or the next free one) |
| `--distro nura` | the [Nura image](#the-nura-image) instead |

Closing the window stops the VM (better: shut zynthian down from its menu, or
`ssh -p 2222 user@localhost sudo poweroff`).

## First steps

- The zynthian UI starts in the window by itself (about half a minute). Click and drag for
  touch; `Ctrl+Alt+G` releases the mouse.
- **Login**: user `user`, password `raspberry`; `sudo` asks for it. Change it (`passwd`) before
  you put the VM on a network others reach.
- **webconf**: <http://localhost:8080> (port 8080 in the VM, not 80), login `user` / `raspberry`.
- **SSH**: `ssh -p 2222 user@localhost` (with the password; no keys in the image: `ssh-copy-id
  -p 2222 user@localhost` adds yours).
- **Remote control over the websocket** (CUIAs, the screen state): through webconf's bridge,
  `ws://localhost:8080/zynws`. The UI's own websocket (port 8370) listens inside the VM only.
- **Sounds**: the image leaves out zynthian's factory content packs (about 2.1 GB), so the SFZ
  chains of some factory snapshots stay silent. To add them: `sudo zynthian-factory-content`.

## Keyboard cheat sheet

**Hold `Esc` for about a second to open the main menu** (Add Chain, Snapshots, Admin, Power, …).
Without it there is little you can do in an empty zynthian. Let go before two seconds: held
longer, `Esc` opens the power menu.

The keyboard stands in for zynthian's four switches and its encoders. Each switch knows three
presses: short, bold (held about 0.3 to 2 seconds) and long (held over 2 seconds).

| Key | Switch | Short | Bold (~1 s) | Long (> 2 s) |
|---|---|---|---|---|
| `Esc`, `Backspace`, `K` | Back | back (the mixer ↔ the launcher) | **main menu** | power menu |
| `Enter`, `L` | Select | select / open (the chain's controls) | options of the item | |
| `I` | Layer | | the chain view | help for the screen |
| `O` | Learn / snapshot | | ZS3s (sub-snapshots) | snapshots |
| arrow keys | | move the selection | | |
| `,` / `.` | encoder 4 | value down / up; with `Shift`, `Ctrl`, `Shift+Ctrl`: encoders 3, 2, 1 | | |
| `0`…`9` | | MIDI program change 0–9 | | |
| `Space` / `Shift+Space` | | all notes off / all sounds off | | |
| `M`, `A` | | start MIDI / audio recording (`Shift`: stop) | | |

Mouse and touch work too: click for a tap, drag to scroll or turn a control.

## The newest state

The image has the `zynthian-ui` package (zynthian-ui's `main`). The work in progress of its
`testing` branch is the package `zynthian-ui-testing`; in the VM (SSH or the console):

```sh
sudo pacman -Syu zynthian-ui-testing    # pacman asks to remove zynthian-ui: answer y
sudo systemctl restart greetd
```

Back: `sudo pacman -S zynthian-ui`, then restart the session the same way. More:
[Arch Linux: the newest state](arch.md#the-newest-state-zynthian-ui-testing).

## The Nura image

The VM with the system of the Nura devices (postmarketOS) instead:
`tools/run_qemu.sh --distro nura` downloads `zynthian-qemu-amd64.img.zst` from nura-builds'
release `zynthian-latest` into `~/.cache/nura-builds` (it needs `zstd` too) and sets its screen
size itself; the image is rebuilt weekly for the developers' VMs only. Login and ports are
the same; it updates with `apk`
([Nura images and packages](nura.md)).

## Limits

- **Audio latency**: the sound goes through QEMU and your desktop's audio server; expect more
  latency and occasional crackles than on a device. Fine for trying things, not for playing live.
- **OpenGL**: virgl needs Mesa's drivers on the host; with NVIDIA's own driver the GL window may
  not work (*unverified*): try `-n`.
- **MIDI controllers**: `run_qemu.sh -U VID:PID` passes a USB device through (needs write access
  to its `/dev/bus/usb` node); without it the VM has no MIDI hardware.
- Performance numbers from the VM are not those of a device.

## More

- [Arch Linux packages](arch.md): the same packages on your own Arch desktop.
- arch-builds' [qemu-image.md](https://github.com/hjanetzek/arch-builds/blob/main/docs/qemu-image.md):
  how the image is built and what is in it.
- zynthian-ui's [qemu-testing.md](https://github.com/hjanetzek/zynthian-ui/blob/main/docs/qemu-testing.md)
  and [QEMU and the base VM](../develop/vms.md): test VMs for development.

## Way 2: plain QEMU

The same VM with QEMU alone:

```sh
curl -LO https://github.com/hjanetzek/arch-builds/releases/download/zynthian-latest/zynthian-arch-amd64.qcow2
curl -LO https://github.com/hjanetzek/arch-builds/releases/download/zynthian-latest/zynthian-arch-amd64.qcow2.sha256
sha256sum -c zynthian-arch-amd64.qcow2.sha256
qemu-img create -f qcow2 -b zynthian-arch-amd64.qcow2 -F qcow2 zynthian-vm.qcow2
```

The last line makes an overlay: the VM writes into `zynthian-vm.qcow2`, the download stays
untouched (delete the overlay to start fresh). A bigger disk: `qemu-img resize zynthian-vm.qcow2
16G` before a boot. Start it:

```sh
OVMF=/usr/share/ovmf/OVMF.fd              # Arch: /usr/share/edk2/x64/OVMF.4m.fd
qemu-system-x86_64 -nodefaults -machine q35 -enable-kvm -cpu host -smp 4 -m 4G \
  -drive if=pflash,format=raw,readonly=on,file=$OVMF \
  -drive file=zynthian-vm.qcow2,format=qcow2,if=none,id=disk,discard=unmap \
  -device virtio-blk-pci,drive=disk,bootindex=0 \
  -device virtio-tablet-pci -device virtio-keyboard-pci \
  -netdev user,id=net,hostfwd=tcp:127.0.0.1:2222-:22,hostfwd=tcp:127.0.0.1:8080-:8080 \
  -device virtio-net-pci,netdev=net,romfile= \
  -device virtio-vga-gl,xres=1280,yres=800 -display gtk,gl=on,show-cursor=on \
  -audiodev pipewire,id=snd -device virtio-sound-pci,audiodev=snd \
  -serial mon:stdio
```

- **Screen size**: as in Way 1, `ZYNTHIAN_OUTPUT_MODE` in the VM's `/etc/default/zynthian`.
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
