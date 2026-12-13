# Tests

zynthian-ui's test suite (`run_tests.sh`) runs in a **QEMU VM of its own**, not on the
developer's machine: `tools/test_vm.sh` creates it, installs what the suite needs, copies a
checkout into it and runs the tests there over SSH (the hermetic tests, the Tk tests under xvfb,
the Qt tests offscreen, the native libraries on a private dummy JACK).

```sh
tools/test_vm.sh status              # running? (start / stop)
tools/test_vm.sh sync                # this checkout -> the VM
tools/test_vm.sh run all             # default + gui + native, with a summary per mode
tools/test_vm.sh run gui -k mixer    # one mode, pytest arguments after it
```

A test VM of your own as an overlay of the base VM: `tools/test_vm.sh -b -d DIR setup`
([QEMU and the base VM](vms.md)).

More: [test-vm.md](https://github.com/hjanetzek/zynthian-ui/blob/main/docs/test-vm.md), [tests/README.md](https://github.com/hjanetzek/zynthian-ui/blob/main/tests/README.md).
