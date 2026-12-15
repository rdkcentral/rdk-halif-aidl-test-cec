---
name: halif-test-cec
description: Use when building the HDMI-CEC VTS, running its L1, L2 or L3 tests on a device or vDevice, or adding a test to it.
---
<!--
If not stated otherwise in this file or this component's LICENSE file the
following copyright and licenses apply:

Copyright 2026 RDK Management

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
-->

# HDMI-CEC VTS

Every command is in `test.xts` and runs from the repository root. Install [xts](https://github.com/rdkcentral/xts_core) with `uv tool install git+https://github.com/rdkcentral/xts_core.git@2.0.0`, then add the alias once:

```bash
xts alias add ./test.xts --name halif-test-cec
xts halif-test-cec test list      # every suite, then every test
```

## Build

```bash
xts halif-test-cec build linux    # or: build arm, after sourcing the cross toolchain
```

- Build on an x86-64 host with CMake 3, such as Ubuntu 22.04. The AIDL tools use x86 `flex` and `bison`, and ut-core 5.1.0 does not configure with CMake 4.
- The output is `build/bin/vts-HdmiCec.tar.gz`. The suites copy it to the device, so build first.
- `RDK_HALIF_AIDL_VERSION` and `UT_CORE_VERSION` choose the versions built against.

## Set up the host, once

1. Run `xts halif-test-cec setup host`. It clones python_raft and ut-raft over SSH, so it needs a GitHub key.
2. In `host/configs/vts_rack_configuration.yml`, set the device's address and login in all three consoles, and fill in `hdmiCECController`. For a vDevice, `device_network_configuration` is an absolute path on this host; the one in the file is an example.
3. In `host/configs/vts_device_configuration.yml`, `platform` must match the rack file.

Keep site addresses and passwords out of commits.

## Run

| Suite | Runs | Connected to the device |
| --- | --- | --- |
| `test core` | L1 and L2 | no CEC device |
| `test l3-send` | L3 SendMessage | a CEC controller: Pulse-Eight adaptor, or the virtual one |
| `test l3-receive` | L3 ReceiveMessage | the same |
| `test scripts` | the host scripts' exit codes | nothing; needs no device |

- A suite exits 0 only when every step passed. Logs go to the directory set in the rack file, `./logs` by default.
- Run one device suite at a time: they share the device.
- Extra arguments go to RAFT, for example `--rack`, `--slotName`, `--debug`, or your own `--config` and `--deviceConfig`.
- To run some of the L1 and L2 tests, edit `test_suites` in `host/configs/vts_hdmicec_testcase_configuration.yaml`.
- The L3 suites rewrite `test_configuration/vts_l3_HdmiCec.yaml`. Restore it with `git checkout` before committing.

## Add a test

1. Register it with `UT_ADD_TEST` in `src/vts_hdmicec_l<level>_tests.cpp`.
2. Add its name to `host/tests/vts_hdmicec_testMenuConfiguration.yaml` and `host/configs/vts_hdmicec_testcase_configuration.yaml`.
3. Describe it in the test specification for its level in `docs/pages/`.
4. Check that `test list` shows it. After editing `test.xts`, run `xts alias refresh halif-test-cec`.
