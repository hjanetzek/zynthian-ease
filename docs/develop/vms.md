# QEMU and the base VM

Test zynthian on Nura in a virtual machine instead of on your desktop or a device: the VM runs
the same Nura image and packages as the devices (kiosk session, PipeWire, the packaged engines
and plugins), is isolated and can be reset at any time.

- The image is nura-builds' amd64 build (`zynthian-qemu-amd64.img.zst` in the release
  [`zynthian-latest`](https://github.com/hjanetzek/nura-builds/releases/tag/zynthian-latest)).
- `tools/run_qemu.sh` starts a VM, `tools/qemu_setup.sh` sets up SSH and sudo,
  `tools/qemu_compare.sh` runs upstream zynthian (Tk) and the Qt port side by side.
- **The base VM**: `tools/vm_new.sh NAME` makes a fresh test VM as an overlay of a prepared base
  VM, with SSH up in about 10 seconds; `tools/vm_new.sh rm NAME` deletes it.
- Upstream's own environment (ZynthianOS' x86-64 "virtual zynthian", no fork changes) has a VM
  of its own: `tools/zynthianos_vm.sh`.

The host needs a working OpenGL render node (`/dev/dri/renderD*`); `run_qemu.sh` stops with an error
otherwise.

More: [qemu-testing.md](https://github.com/hjanetzek/zynthian-ui/blob/main/docs/qemu-testing.md), [test-vm.md](https://github.com/hjanetzek/zynthian-ui/blob/main/docs/test-vm.md),
[zynthianos-vm.md](https://github.com/hjanetzek/zynthian-ui/blob/main/docs/zynthianos-vm.md).
