import pytest
from compas.geometry import Box
from compas.geometry import Frame

from compas_assembly.algorithms import assembly_interfaces
from compas_assembly.algorithms import assembly_interfaces_numpy
from compas_assembly.datastructures import Assembly
from compas_assembly.datastructures import Block


def stack(count):
    """A column of unit cubes, each resting on the one below."""
    assembly = Assembly()
    for i in range(count):
        assembly.add_block(Block.from_shape(Box(1, 1, 1, frame=Frame([0, 0, i + 0.5]))))
    return assembly


@pytest.mark.parametrize("find", [assembly_interfaces, assembly_interfaces_numpy])
def test_stacked_blocks_touch_their_neighbours_only(find):
    assembly = stack(4)
    find(assembly, amin=1e-3)
    assert assembly.graph.number_of_edges() == 3
    for u, v in assembly.graph.edges():
        assert abs(u - v) == 1
        (interface,) = assembly.graph.edge_attribute((u, v), "interfaces")
        assert interface.polygon.area == pytest.approx(1.0)


@pytest.mark.parametrize("find", [assembly_interfaces, assembly_interfaces_numpy])
def test_finding_interfaces_again_does_not_duplicate_them(find):
    assembly = stack(3)
    find(assembly, amin=1e-3)
    find(assembly, amin=1e-3)
    assert assembly.graph.number_of_edges() == 2


def test_both_algorithms_agree():
    a, b = stack(5), stack(5)
    assembly_interfaces(a, amin=1e-3)
    assembly_interfaces_numpy(b, amin=1e-3)
    assert sorted(a.graph.edges()) == sorted(b.graph.edges())
