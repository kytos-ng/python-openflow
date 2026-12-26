"""Test of v0x04 flow_instructions module."""
import struct

import pytest

from pyof.foundation.exceptions import UnpackException
from pyof.utils import unpack
from pyof.v0x04.common.action import (
    ActionExperimenterDefault, ActionOutput, ListOfActions)
from pyof.v0x04.common.flow_instructions import (
    InstructionApplyAction, InstructionType, ListOfInstruction)
from pyof.v0x04.controller2switch.flow_mod import FlowMod, FlowModCommand


class TestInstructionUnpack:
    """Instruction unpack tests."""

    @staticmethod
    def _flow_mod(instruction):
        """Return a packed FlowMod and the offset of its only instruction."""
        flow_mod = FlowMod(xid=1, command=FlowModCommand.OFPFC_ADD,
                           instructions=[instruction])
        raw = bytearray(flow_mod.pack())
        return raw, len(raw) - instruction.get_size()

    def test_unpack_experimenter_instruction(self):
        """OFPIT_EXPERIMENTER instruction raises UnpackException."""
        buff = struct.pack('!HHI', InstructionType.OFPIT_EXPERIMENTER, 8,
                           0xFF000002)
        with pytest.raises(UnpackException):
            ListOfInstruction().unpack(buff)

    def test_unpack_flow_mod_experimenter_instruction(self):
        """FlowMod with an OFPIT_EXPERIMENTER instruction raises
        UnpackException."""
        instruction = InstructionApplyAction(
            actions=ListOfActions([ActionOutput(port=1)]))
        raw, offset = self._flow_mod(instruction)
        struct.pack_into('!HHI', raw, offset,
                         InstructionType.OFPIT_EXPERIMENTER,
                         instruction.get_size(), 0xFF000002)
        with pytest.raises(UnpackException):
            unpack(bytes(raw))

    def test_unpack_flow_mod_experimenter_action(self):
        """Experimenter actions inside an instruction still unpack."""
        action = ActionExperimenterDefault(length=16, experimenter=0xFF000002,
                                           body=b'\x00' * 8)
        instruction = InstructionApplyAction(
            actions=ListOfActions([action]))
        raw, _ = self._flow_mod(instruction)
        flow_mod = unpack(bytes(raw))
        unpacked = flow_mod.instructions[0]
        assert isinstance(unpacked, InstructionApplyAction)
        assert isinstance(unpacked.actions[0], ActionExperimenterDefault)
        assert unpacked.actions[0].experimenter == 0xFF000002
