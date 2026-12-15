#!/usr/bin/env python3
#** *****************************************************************************
# *
# * If not stated otherwise in this file or this component's LICENSE file the
# * following copyright and licenses apply:
# *
# * Copyright 2026 RDK Management
# *
# * Licensed under the Apache License, Version 2.0 (the "License");
# * you may not use this file except in compliance with the License.
# * You may obtain a copy of the License at
# *
# * http://www.apache.org/licenses/LICENSE-2.0
# *
# * Unless required by applicable law or agreed to in writing, software
# * distributed under the License is distributed on an "AS IS" BASIS,
# * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# * See the License for the specific language governing permissions and
# * limitations under the License.
# *
#* ******************************************************************************

import os
import runpy
import sys
import unittest
from types import SimpleNamespace
from unittest import mock

TESTS_DIR = os.path.join(os.path.dirname(os.path.realpath(__file__)), "..")
SCRIPTS = (
    "vts_hdmicec_L1_L2_tests.py",
    "vts_hdmicec_L3_SendMessage.py",
    "vts_hdmicec_L3_ReceiveMessage.py",
)
# Stood in by mocks, so the tests run on a host with nothing installed.
MOCKED_MODULES = (
    "raft",
    "raft.framework",
    "raft.framework.core",
    "raft.framework.core.logModule",
    "raft.framework.plugins",
    "raft.framework.plugins.ut_raft",
    "raft.framework.plugins.ut_raft.configRead",
    "raft.framework.plugins.ut_raft.utBaseUtils",
    "raft.framework.plugins.ut_raft.utSuiteNavigator",
    "yaml",
)


class ExitCodeTests(unittest.TestCase):
    """Runs each script as __main__ and checks the exit code it gives a runner."""

    def exitCodes(self, result, failedSteps):
        class FakeTest:
            def __init__(self, *args, **kwargs):
                self.summaryLog = SimpleNamespace(totalStepsFailed=failedSteps)

            def run(self, powerOff=True):
                return result

        mocked = {name: mock.MagicMock() for name in MOCKED_MODULES}
        mocked["raft.framework.plugins.ut_raft"].utHelperClass = object
        codes = {}
        with mock.patch.dict(sys.modules, mocked), \
                mock.patch.object(sys, "path", [TESTS_DIR] + sys.path):
            sys.modules.pop("vts_hdmicec_helper", None)
            import vts_hdmicec_helper
            with mock.patch.object(vts_hdmicec_helper, "hdmiCecHelperClass", FakeTest):
                for script in SCRIPTS:
                    with self.assertRaises(SystemExit) as raised:
                        runpy.run_path(os.path.join(TESTS_DIR, script), run_name="__main__")
                    codes[script] = raised.exception.code
        return codes

    def test_a_passing_run_exits_zero(self):
        self.assertEqual(self.exitCodes(True, 0), dict.fromkeys(SCRIPTS, 0))

    def test_a_failed_result_exits_non_zero(self):
        self.assertEqual(self.exitCodes(False, 0), dict.fromkeys(SCRIPTS, 1))

    def test_a_failed_step_exits_non_zero_when_run_returns_true(self):
        self.assertEqual(self.exitCodes(True, 1), dict.fromkeys(SCRIPTS, 1))


if __name__ == "__main__":
    unittest.main()
