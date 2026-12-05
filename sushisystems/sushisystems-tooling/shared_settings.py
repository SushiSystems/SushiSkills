# shared_settings.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Holds the settings every Sushi Systems repository shares: tooling, licence, logger and test times.

The settings run copies each one a repository's tools/settings.py lacks; SushiSkills imports them.
"""

from __future__ import annotations

K_TOOLING_PACKAGE = "sushicore"
K_TOOLING_MINIMUM_VERSION = "0.21.1"
K_TOOLING_SIBLING_SOURCE = "sushicore/source"
K_LICENSE_HOLDER = "Mustafa Garip & Sushi Systems"
K_LICENSE_COMPANY = "Sushi Systems"
K_LICENSE_SITE = "https://sushisystems.io"
K_LICENSE_OPEN_LINES: tuple[str, ...] = ("Licensed under the Apache License 2.0. See LICENSE.",)
K_LICENSE_CLOSED_LINES: tuple[str, ...] = ("All rights reserved. No licence is granted.",)
K_LICENSE_OPEN_BOX_LINES: tuple[str, ...] = (
    'Licensed under the Apache License, Version 2.0 (the "License"); you',
    "may not use this file except in compliance with the License. You may",
    "obtain a copy of the License at",
    "",
    "    https://www.apache.org/licenses/LICENSE-2.0",
    "",
    "Unless required by applicable law or agreed to in writing, software",
    'distributed under the License is distributed on an "AS IS" BASIS,',
    "WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or",
    "implied. See the License for the specific language governing",
    "permissions and limitations under the License.",
)
K_LICENSE_CLOSED_BOX_LINES: tuple[str, ...] = (
    "All rights reserved.",
    "",
    "This file is proprietary and confidential. No licence is granted.",
    "Copying, modifying, distributing or using it, in whole or in part,",
    "requires prior written permission from Sushi Systems.",
)
K_LOGGER_MACRO_PREFIX = "SL"
K_LOGGER_NAMESPACE = "SushiLog"
K_LOGGER_C_PREFIX = "sl_"
K_TEST_TIMES: dict[str, float] = {
    "small_test_s": 0.1,
    "medium_test_s": 5,
    "large_test_s": 30,
    "pre_merge_s": 600,
}
