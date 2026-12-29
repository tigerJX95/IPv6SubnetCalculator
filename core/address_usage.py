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

"""依据特殊用途前缀识别 IPv6 网络的部署适用性；不影响数学计算。"""
from core.localized_text import text as tx, join_text as jt
from dataclasses import dataclass
from ipaddress import IPv6Network


IANA_REGISTRY_UPDATED = '2025-10-09'


@dataclass(frozen=True)
class RegistryDetails:
    prefix: str
    attributes: str
    footnote: str = ''

    def as_text(self):
        values = {'1': tx('是'), '0': tx('否'), '-': tx('未登记'), '?': tx('不适用')}
        lines = [
            tx('IANA 登记前缀：{0}（登记表更新：{1}）', self.prefix, IANA_REGISTRY_UPDATED),
            tx('源地址：{0}；目的地址：{1}；可转发：{2}；全球可达：{3}；协议保留：{4}',
               *(values[value] for value in self.attributes)),
        ]
        if self.footnote:
            lines.append(self.footnote)
        lines.append(tx('登记属性不代表实际网络连通性。'))
        return jt('\n', lines)


@dataclass(frozen=True)
class AddressUsage:
    name: str
    guidance: str
    reference: str
    level: str  # 信息、注意、警告
    registry: RegistryDetails | None = None


# IANA IPv6 Special-Purpose Address Space snapshot (2025-10-09).
# Source, Destination, Forwardable, Globally Reachable, Reserved-by-Protocol.
# 1=True, 0=False, -=blank, ?=N/A. Preserve the distinctions and footnotes.
_IANA_ATTRIBUTES = {
    '::1/128': '00001', '::/128': '10001', '::ffff:0:0/96': '00001',
    '64:ff9b::/96': '11110', '64:ff9b:1::/48': '11100', '100::/64': '11100',
    '100:0:0:1::/64': '10000', '2001::/23': '00000', '2001::/32': '111?0',
    '2001:1::1/128': '11110', '2001:1::2/128': '11110', '2001:1::3/128': '11110',
    '2001:2::/48': '11100', '2001:3::/32': '11110', '2001:4:112::/48': '11110',
    '2001:10::/28': '-----', '2001:20::/28': '11110', '2001:30::/28': '11110',
    '2001:db8::/32': '00000', '2002::/16': '111?0', '2620:4f:8000::/48': '11110',
    '3fff::/20': '00000', '5f00::/16': '11100', 'fc00::/7': '11100', 'fe80::/10': '11001',
}
_IANA_FOOTNOTES = {
    '2001::/23': tx('以上登记属性可被更具体的分配覆盖。'),
    '2001::/32': tx('Teredo 可达性条件见 RFC 4380 第 5 节。'),
    '2002::/16': tx('6to4 可达性条件见 RFC 3056。'),
    'fc00::/7': tx('ULA 不在全球互联网中路由，详见 RFC 4193。'),
}


# 更具体的前缀必须优先于其上层范围。条目保留常见且有明确部署意义的用途类别。
_ENTRIES = (
    ('::/128', tx('未指定地址'), tx('不可作为普通网络接口或终端地址分配；仅用于协议规定的特殊场景。'), 'RFC 4291', tx('警告')),
    ('::1/128', tx('环回地址'), tx('仅用于本机通信，不可分配到普通网络接口进行设备互联。'), 'RFC 4291', tx('警告')),
    ('::ffff:0:0/96', tx('IPv4 映射地址'), tx('用于在软件接口中表示 IPv4 地址。RFC 10076 将 IPv4 映射地址策略项的默认地址选择优先级从 35 降至 20。'), 'RFC 4291 / RFC 10076', tx('警告')),
    ('64:ff9b::/96', tx('IPv4/IPv6 转换地址'), tx('用于 NAT64 等 IPv4/IPv6 转换场景，不应当作普通终端公网地址池使用。'), 'RFC 6052', tx('注意')),
    ('64:ff9b:1::/48', tx('本地 IPv4/IPv6 转换地址'), tx('供特定网络中的地址转换使用，需按部署规范配置，非普通公网地址池。'), 'RFC 8215', tx('注意')),
    ('100::/64', tx('丢弃专用地址'), tx('用于丢弃流量等规定用途，不应当作普通互联地址使用。'), 'RFC 6666', tx('警告')),
    ('100:0:0:1::/64', tx('IPv6 占位前缀'), tx('用于 RFC 9780 定义的协议封装等用途，不应作为实际终端地址分配。'), 'RFC 9780', tx('警告')),
    ('fec0::/10', tx('旧式站点本地地址（已废弃）'), tx('旧式站点本地地址已由 RFC 3879 废弃，不应用于新网络部署；内部网络请优先采用按规范生成的 ULA。'), 'RFC 3879 / RFC 4193', tx('警告')),
    ('2001::/32', tx('Teredo 隧道地址'), tx('历史 IPv6 过渡机制地址，不建议用于新建 IPv6 网络的普通地址分配。'), 'RFC 4380', tx('注意')),
    ('2001:1::1/128', tx('PCP 服务任播地址'), tx('用于发现端口控制协议（PCP）服务，不应用作普通地址池。'), 'RFC 7723', tx('注意')),
    ('2001:1::2/128', tx('TURN 服务任播地址'), tx('用于发现 TURN 中继服务，不应用作普通地址池。'), 'RFC 8155', tx('注意')),
    ('2001:1::3/128', tx('DNS-SD 服务注册协议任播地址'), tx('用于发现 DNS-SD 服务注册协议的注册服务，不应用作普通地址池。'), 'RFC 9665', tx('注意')),
    ('2001:3::/32', tx('AMT 自动组播隧道地址'), tx('用于自动组播隧道（AMT），不应用作普通地址池。'), 'RFC 7450', tx('注意')),
    ('2001:4:112::/48', tx('AS112 IPv6 服务地址'), tx('用于 AS112 DNS 服务，不应用作普通地址池。'), 'RFC 7535', tx('注意')),
    ('2001:10::/28', tx('旧式 ORCHID 地址（已废弃）'), tx('原 ORCHID 分配已终止，不应用于新部署。'), 'RFC 4843 / IANA', tx('警告')),
    ('2001:30::/28', tx('无人机远程标识 DET 前缀'), tx('用于无人机远程标识协议的实体标签，不应用作普通地址池。'), 'RFC 9374', tx('注意')),
    ('2620:4f:8000::/48', tx('AS112 直接委派服务地址'), tx('用于 AS112 直接委派的 DNS 服务，不应用作普通地址池。'), 'RFC 7534', tx('注意')),
    ('2001:20::/28', tx('ORCHIDv2 标识符地址'), tx('用于特定协议的加密哈希标识符，不属于普通单播网络地址分配空间。'), 'RFC 7343', tx('注意')),
    ('2001:2::/48', tx('基准测试地址'), tx('用于性能基准测试，不应用于实际公网地址分配。'), 'RFC 5180', tx('警告')),
    ('2001:db8::/32', tx('文档示例地址'), tx('保留供文档与教学示例使用，不可用于真实公网地址部署。'), 'RFC 3849', tx('警告')),
    ('3fff::/20', tx('文档示例地址'), tx('保留供文档与教学示例使用，不可用于真实公网地址部署。'), 'RFC 9637', tx('警告')),
    ('2002::/16', tx('6to4 隧道地址'), tx('属于历史 IPv6 过渡机制，不建议用于新建网络的普通互联。RFC 10076 将默认地址选择优先级从 30 降至 5，与 Teredo 相同。'), 'RFC 3056 / RFC 7526 / RFC 10076', tx('注意')),
    ('5f00::/16', tx('SRv6 SID 地址'), tx('用于段路由标识符（SID），应按相应网络架构规划，不宜作为普通地址池使用。'), 'RFC 9602', tx('注意')),
    ('fc00::/7', tx('唯一本地地址空间（ULA）'), tx('ULA 供内部网络使用，全球不可达。RFC 10076 将普通 ULA 的默认地址选择优先级从 3 提至 30。已知本地前缀需由主机结合网络信息识别。'), 'RFC 4193 / RFC 10076', tx('注意')),
    ('fc00::/8', tx('ULA 保留分配部分'), tx('此范围属于 ULA 保留分配部分。RFC 4193 的本地自行分配和 RFC 10076 的已知本地前缀自动识别均在 fd00::/8 内定义。'), 'RFC 4193 / RFC 10076', tx('注意')),
    ('fd00::/8', tx('唯一本地地址（ULA）'), tx('适合内部 IPv6 网络及 VPN 站点互联，全球不可达，建议随机生成 ULA /48 前缀。支持 RFC 10076 的主机可依据接口地址或路由器通告识别已知本地前缀，并优先选择源和目的地址均匹配的 ULA 地址对。'), 'RFC 4193 / RFC 10076', tx('信息')),
    ('fe80::/10', tx('链路本地地址'), tx('用于单链路上的通信，不应作为跨路由器或公网互联的地址资源。'), 'RFC 4291', tx('注意')),
    ('ff02::1:ff00:0/104', tx('IPv6 请求节点组播地址'), tx('此链路本地组播范围供邻居发现使用，由单播或任播地址的低 24 位确定。RFC 10028 将对应的动态组 ID 范围列为请求节点用途。'), 'RFC 4291 / RFC 10028', tx('警告')),
    ('ff00::/8', tx('IPv6 组播地址'), tx('用于组播通信，不是普通单播终端地址，不适用于常规单播子网部署。'), 'RFC 4291', tx('警告')),
    # IETF 协议分配范围可能包含更具体的特殊登记项；不以宽泛类别取代细项。
    ('2001::/23', tx('IETF 协议专用地址空间'), tx('用于 IETF 协议相关分配；是否可在具体网络部署须依据更具体的地址用途规范，不能直接视为普通公网地址池。'), 'RFC 2928 / IANA', tx('注意')),
)
def _registry_for(cidr):
    prefix = 'fc00::/7' if cidr in ('fc00::/8', 'fd00::/8') else cidr
    if prefix in _IANA_ATTRIBUTES:
        return RegistryDetails(prefix, _IANA_ATTRIBUTES[prefix], _IANA_FOOTNOTES.get(prefix, ''))
    return None


_REGISTERED = tuple((IPv6Network(cidr), AddressUsage(name, desc, ref, level, _registry_for(cidr)))
                    for cidr, name, desc, ref, level in _ENTRIES)
_IANA_NETWORKS = tuple(map(IPv6Network, _IANA_ATTRIBUTES))
_GLOBAL_UNICAST = IPv6Network('2000::/3')


def describe_network(network: IPv6Network) -> AddressUsage:
    """对整个输入前缀进行判断；跨越多个地址类别时给出混合范围提醒。"""
    if not isinstance(network, IPv6Network):
        raise TypeError(tx('network 必须是 IPv6Network'))
    specific = [(block.prefixlen, usage) for block, usage in _REGISTERED if network.subnet_of(block)]
    contains_registration = any(block != network and block.subnet_of(network) for block in _IANA_NETWORKS)
    if specific and not contains_registration:
        # 优先更具体的用途，不能因宽泛的 IETF 分配段覆盖 Teredo 等细分地址。
        _, selected = max(specific, key=lambda item: item[0])
        return selected
    if any(network.overlaps(block) for block, _ in _REGISTERED):
        return AddressUsage(tx('混合地址范围'),
            tx('该网络覆盖多个不同用途的 IPv6 地址范围，其中包含受限或特殊用途地址；不能将全部计算出的子网视为适合普通公网部署。请进一步缩小前缀分别判断。'),
            'IANA IPv6 Special-Purpose Address Registry', tx('注意'))
    # 00fd:xxxx 不是 fd00:xxxx。单独提醒易混淆的书写形式，避免误称为 ULA。
    if network.network_address.packed[0] == 0 and (int(network.network_address) >> 112) == 0xfd and network.prefixlen >= 16:
        return AddressUsage(tx('非 ULA 地址（00fd 前缀）'),
            tx('该地址展开后的第一组为 00fd。本地分配的 ULA 属于 fd00::/8，首字节必须为 fd。例如 fd:1000:: 展开后以 00fd:1000 开头，与 fd00:1000:: 不同。如用于内部网络，请核实输入，部署前可核对 IANA 登记。'),
            'RFC 4291 / RFC 4193 / IANA', tx('注意'))
    if network.subnet_of(_GLOBAL_UNICAST):
        return AddressUsage(tx('全球单播地址范围'),
            tx('可进行全球单播子网规划，但实际公网互联仍取决于合法地址分配、运营商路由与网络配置；计算结果不等于已获分配或公网可达。'),
            'RFC 4291 / IANA', tx('信息'))
    return AddressUsage(tx('其他或保留 IPv6 地址范围'),
        tx('未归入本工具内置的常见可部署地址类别；不应据此将其当作已分配的全球单播地址。部署前请核对 IANA 和适用标准。'),
        'IANA', tx('注意'))
