import pytest

from middlewared.plugins.network import InterfaceService


no_primary_alias_no_op = (
    {
        "aliases": [
            {"address": "1.1.1.1", "type": "INET", "netmask": 24},
            {"address": "3.3.3.3", "type": "INET", "netmask": 24},
            {"address": "2.2.2.2", "type": "INET", "netmask": 24},
        ],
    },
    (["1.1.1.1", "3.3.3.3", "2.2.2.2"], [], []),
)

single_alias_no_op = (
    {
        "aliases": [
            {"address": "1.1.1.1", "type": "INET", "netmask": 24},
        ],
        "primary_alias": "1.1.1.1",
    },
    (["1.1.1.1"], [], []),
)

primary_alias_already_first_no_op = (
    {
        "aliases": [
            {"address": "1.1.1.1", "type": "INET", "netmask": 24},
            {"address": "2.2.2.2", "type": "INET", "netmask": 24},
            {"address": "3.3.3.3", "type": "INET", "netmask": 24},
        ],
        "primary_alias": "1.1.1.1",
    },
    (["1.1.1.1", "2.2.2.2", "3.3.3.3"], [], []),
)

primary_alias_moves_from_middle = (
    {
        "aliases": [
            {"address": "1.1.1.1", "type": "INET", "netmask": 24},
            {"address": "2.2.2.2", "type": "INET", "netmask": 24},
            {"address": "3.3.3.3", "type": "INET", "netmask": 24},
        ],
        "primary_alias": "2.2.2.2",
    },
    (["2.2.2.2", "1.1.1.1", "3.3.3.3"], [], []),
)

primary_alias_moves_from_last = (
    {
        "aliases": [
            {"address": "1.1.1.1", "type": "INET", "netmask": 24},
            {"address": "2.2.2.2", "type": "INET", "netmask": 24},
            {"address": "3.3.3.3", "type": "INET", "netmask": 24},
        ],
        "primary_alias": "3.3.3.3",
    },
    (["3.3.3.3", "1.1.1.1", "2.2.2.2"], [], []),
)

ha_primary_reorders_failover_in_lockstep = (
    {
        "aliases": [
            {"address": "1.1.1.1", "type": "INET", "netmask": 24},
            {"address": "2.2.2.2", "type": "INET", "netmask": 24},
            {"address": "3.3.3.3", "type": "INET", "netmask": 24},
        ],
        "failover_aliases": [
            {"address": "1.1.1.10", "type": "INET"},
            {"address": "2.2.2.10", "type": "INET"},
            {"address": "3.3.3.10", "type": "INET"},
        ],
        "failover_virtual_aliases": [
            {"address": "1.1.1.20", "type": "INET"},
            {"address": "2.2.2.20", "type": "INET"},
            {"address": "3.3.3.20", "type": "INET"},
        ],
        "primary_alias": "3.3.3.3",
    },
    (
        ["3.3.3.3", "1.1.1.1", "2.2.2.2"],
        ["3.3.3.10", "1.1.1.10", "2.2.2.10"],
        ["3.3.3.20", "1.1.1.20", "2.2.2.20"],
    ),
)

ha_short_failover_aliases_no_crash = (
    {
        "aliases": [
            {"address": "1.1.1.1", "type": "INET", "netmask": 24},
            {"address": "2.2.2.2", "type": "INET", "netmask": 24},
            {"address": "3.3.3.3", "type": "INET", "netmask": 24},
        ],
        "failover_aliases": [
            {"address": "1.1.1.10", "type": "INET"},
        ],
        "primary_alias": "3.3.3.3",
    },
    (["3.3.3.3", "1.1.1.1", "2.2.2.2"], ["1.1.1.10"], []),
)

ipv6_primary_alias_moves_from_last = (
    {
        "aliases": [
            {"address": "aaaa:bbbb:cccc:dddd::1", "type": "INET6", "netmask": 64},
            {"address": "aaaa:bbbb:cccc:eeee::1", "type": "INET6", "netmask": 64},
            {"address": "aaaa:bbbb:cccc:ffff::1", "type": "INET6", "netmask": 64},
        ],
        "primary_alias": "aaaa:bbbb:cccc:ffff::1",
    },
    (["aaaa:bbbb:cccc:ffff::1", "aaaa:bbbb:cccc:dddd::1", "aaaa:bbbb:cccc:eeee::1"], [], []),
)


@pytest.mark.parametrize("data, result", [
    no_primary_alias_no_op,
    single_alias_no_op,
    primary_alias_already_first_no_op,
    primary_alias_moves_from_middle,
    primary_alias_moves_from_last,
    ha_primary_reorders_failover_in_lockstep,
    ha_short_failover_aliases_no_crash,
    ipv6_primary_alias_moves_from_last,
])
def test_reorder_aliases(data, result):
    InterfaceService._reorder_aliases(data)
    assert [a["address"] for a in data["aliases"]] == result[0]
    assert [a["address"] for a in data.get("failover_aliases", [])] == result[1]
    assert [a["address"] for a in data.get("failover_virtual_aliases", [])] == result[2]
