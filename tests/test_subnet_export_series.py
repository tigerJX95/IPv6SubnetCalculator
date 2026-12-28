# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 IPv6SubnetCalculator contributors
"""Differential tests for subnet rendering, row identity and export batches."""
from ipaddress import IPv6Network
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from threading import Event
from unittest import TestCase
from xml.etree import ElementTree
from zipfile import ZipFile

from core.batch_availability import check_batch_availability
from core.subnet_export import _iter_subnets, export_all, ExportCancelled, page_subnets
from core.subnet_list import analyze_subnet_list


class SubnetSeriesTests(TestCase):
    def check_window(self, net, prefix, start, count):
        self.assertLessEqual(start + count, 1 << (prefix - net.prefixlen))
        step = 1 << (128 - prefix)
        first = int(net.network_address) + start * step
        reference = [str(IPv6Network((first + i * step, prefix))) for i in range(count)]
        self.assertEqual(list(_iter_subnets(net, prefix, count, None, start)), reference)

    def test_all_prefix_lengths_and_carries(self):
        rng = Random(147)
        zero = IPv6Network('::/0')
        for prefix in range(129):
            size = 1 << prefix
            boundary = 1 << (prefix % 16 or 16)
            for start in (0, max(0, size - 35), rng.randrange(size), max(0, boundary - 5)):
                with self.subTest(prefix=prefix, start=start):
                    self.check_window(zero, prefix, start, min(35, size - start))
        for cidr, prefix in [('2001:0:0:1::/64', 96), ('2001:0:0:abcc::/63', 80),
                             ('2001:db8:1234:abcd::/64', 127), ('fe80::/10', 56),
                             ('::ffff:0:0/96', 128), ('ffff:ffff:ffff:ffff::/64', 115)]:
            self.check_window(IPv6Network(cidr), prefix, 65530, 30)

    def test_mapped_notation_and_maximum_page(self):
        net = IPv6Network('::/0')
        for prefix in (96, 104, 112, 120, 128):
            for base in (0xffff << 32, 1 << 48):
                self.check_window(net, prefix, (base >> (128-prefix)) - 5, 15)
        last = page_subnets(net, 128, ((1 << 128) + 199) // 200, 200)
        self.assertEqual(last[-1], (1 << 128, 'ffff:ffff:ffff:ffff:ffff:ffff:ffff:ffff/128'))

    def test_progress_partial_batch_and_large_indices(self):
        net = IPv6Network('::/0')
        end = 1 << 128
        start = end - 2048
        expected = [str(IPv6Network((i, 128))) for i in range(start-1, end)]
        with TemporaryDirectory() as temp:
            for fmt in ('txt', 'xlsx'):
                updates = []
                path = Path(temp) / ('out.' + fmt)
                export_all(path, net, 128, fmt, start=start, end=end,
                           progress=lambda done, total: updates.append((done, total)))
                self.assertEqual(updates, [(1024, 2049), (2048, 2049), (2049, 2049)])
                if fmt == 'txt':
                    self.assertEqual(path.read_bytes(), ('\n'.join(expected) + '\n').encode())
                else:
                    with ZipFile(path) as z:
                        self.assertIsNone(z.testzip())
                        sheet = ElementTree.fromstring(z.read('xl/worksheets/sheet1.xml'))
                        rows = sheet.findall('.//{*}sheetData/{*}row')[1:]
                        self.assertEqual([r[1].findtext('{*}is/{*}t') for r in rows], expected)
                        self.assertEqual([r[0].findtext('{*}is/{*}t') for r in rows],
                                         [str(i) for i in range(start, end+1)])
                saved = path.read_bytes()
                stop = Event()
                with self.assertRaises(ExportCancelled):
                    export_all(path, net, 128, fmt, end=2049, stop=stop,
                               progress=lambda done, total: stop.set())
                self.assertEqual(path.read_bytes(), saved)
                self.assertFalse(list(Path(temp).glob('.ipv6-export-*')))

    def test_duplicates_and_language_change(self):
        text = '::1/124\n# skip\n::/124\n::1/124\n'
        result = analyze_subnet_list(text)
        self.assertEqual([(r.line, r.normalized) for r in result.records], [(1, True), (3, False), (4, True)])
        self.assertEqual(result.duplicate_pairs, 3)
        batch = check_batch_availability('::1/128', text)
        for label in ('lang1', 'lang2'):
            headers, rows = batch.range_table('all_candidates', lambda v: label + str(v))
            self.assertTrue(all(x.startswith(label) for x in headers))
            self.assertEqual([r[1] for r in rows], [1, 3, 4])
            self.assertTrue(all(r[4] == label + '部分占用' for r in rows))
            self.assertEqual([r[8] for r in rows], [label + x for x in ('是', '否', '是')])

    def test_status_labels_are_scoped_to_one_export(self):
        batch = check_batch_availability('::/127', '::/128\n::/126\n::4/128\n::/126')
        for language in ('a', 'b'):
            calls = []

            def render(value):
                calls.append(str(value))
                return language + str(value)

            _, rows = batch.range_table('all_candidates', render)
            expected = ['全部占用', '部分占用', '全部空闲', '部分占用']
            self.assertEqual([row[4] for row in rows], [language + value for value in expected])
            for value in set(expected):
                self.assertEqual(calls.count(value), 1)
