"""Testing FlowMatch structure."""
import pytest

from pyof.v0x01.common import flow_match


class TestMatch:
    """Test Match structure."""

    def setup_method(self):
        """Basic setup for test."""
        self.message = flow_match.Match()
        self.message.in_port = 22
        self.message.dl_src = [1, 2, 3, 4, 5, 6]
        self.message.dl_dst = [1, 2, 3, 4, 5, 6]
        self.message.dl_vlan = 1
        self.message.dl_vlan_pcp = 1
        self.message.dl_type = 1
        self.message.nw_tos = 1
        self.message.nw_proto = 1
        self.message.nw_src = [192, 168, 0, 1]
        self.message.nw_dst = [192, 168, 0, 2]
        self.message.tp_src = 22
        self.message.tp_dst = 22

    def test_get_size(self):
        """[Common/FlowMatch] - size 40."""
        assert self.message.get_size() == 40

    def test_pack_unpack(self):
        """[Common/FlowMatch] - packing and unpacking."""
        pack = self.message.pack()
        unpacked = flow_match.Match()
        unpacked.unpack(pack)
        assert self.message.pack() == unpacked.pack()

    @pytest.mark.skip('Not yet implemented')
    def test_pack(self):
        """[Common/FlowMatch] - packing."""
        pass

    @pytest.mark.parametrize('src_bits,dst_bits,src_prefix,dst_prefix', [
        (0, 0, 32, 32),
        (8, 19, 24, 13),
        (32, 63, 0, 0),
        (41, 1, 0, 31),
    ])
    def test_unpack(self, src_bits, dst_bits, src_prefix, dst_prefix):
        """Decode each wildcard count without changing the wire encoding."""
        wildcards = (src_bits << 8) | (dst_bits << 14)
        packed = wildcards.to_bytes(4, 'big') + self.message.pack()[4:]
        unpacked = flow_match.Match()
        unpacked.unpack(b'prefix' + packed, offset=6)

        assert unpacked.nw_src.netmask == src_prefix
        assert unpacked.nw_dst.netmask == dst_prefix
        assert unpacked.pack() == packed
