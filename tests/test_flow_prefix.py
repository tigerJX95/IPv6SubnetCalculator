# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 IPv6SubnetCalculator contributors
#
# This file is part of IPv6SubnetCalculator.
# IPv6SubnetCalculator is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# IPv6SubnetCalculator is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with IPv6SubnetCalculator. If not, see <https://www.gnu.org/licenses/>.


import unittest
from core.ipv6_core import calculate, locate_subnet, subnet_at_index


class Boundary(unittest.TestCase):
    def verify(self, prefix):
        r = calculate(f"2001:db8:7::1/{prefix}", "128", preview_limit=1)
        size = 1 << (128 - prefix)
        self.assertEqual(r.subnet_count, size)
        self.assertEqual(int(r.end_address) - int(r.start_address) + 1, size)
        for index in {0, size // 2, size - 1}:
            sub = subnet_at_index(r.network, 128, index + 1)
            self.assertEqual(int(sub.network_address), int(r.start_address) + index)
            self.assertEqual(locate_subnet(r.network, 128, str(sub.network_address)), index + 1)


for p in range(129):
    setattr(Boundary, f"test_prefix_{p}", lambda self, p=p: self.verify(p))

if __name__ == "__main__":
    unittest.main()
