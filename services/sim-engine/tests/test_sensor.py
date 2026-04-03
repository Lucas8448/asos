import random
from dataclasses import dataclass

from src.engine.sensor import Contact, SensorModel


@dataclass
class FakeTarget:
    id: str
    pos: tuple[float, float]
    asset_class: str


def test_in_range_detected():
    model = SensorModel.from_class("scout")
    target = FakeTarget(id="t1", pos=(5.0, 0.0), asset_class="scout")
    contacts = model.get_contacts(agent_pos=(0.0, 0.0), agent_heading=0.0, targets=[target])
    assert len(contacts) == 1
    assert contacts[0].id == "t1"


def test_out_of_range_not_detected():
    model = SensorModel.from_class("scout")
    target = FakeTarget(id="t1", pos=(15.0, 0.0), asset_class="scout")
    contacts = model.get_contacts(agent_pos=(0.0, 0.0), agent_heading=0.0, targets=[target])
    assert len(contacts) == 0


def test_fov_filtering_scout():
    model = SensorModel.from_class("scout")
    target_north = FakeTarget(id="north", pos=(0.0, 5.0), asset_class="scout")
    target_near = FakeTarget(id="near", pos=(4.0 * 0.985, 4.0 * 0.174), asset_class="scout")

    contacts_north = model.get_contacts(agent_pos=(0.0, 0.0), agent_heading=0.0, targets=[target_north])
    assert len(contacts_north) == 0

    contacts_near = model.get_contacts(agent_pos=(0.0, 0.0), agent_heading=0.0, targets=[target_near])
    assert len(contacts_near) == 1
    assert contacts_near[0].id == "near"


def test_relay_360_fov():
    model = SensorModel.from_class("relay")
    targets = [
        FakeTarget(id=f"t{i}", pos=(0.0, 0.0), asset_class="relay")
        for i in range(5)
    ]
    targets[0] = FakeTarget(id="t0", pos=(1.0, 0.0), asset_class="relay")
    targets[1] = FakeTarget(id="t1", pos=(-1.0, 0.0), asset_class="relay")
    targets[2] = FakeTarget(id="t2", pos=(0.0, 1.0), asset_class="relay")
    targets[3] = FakeTarget(id="t3", pos=(0.0, -1.0), asset_class="relay")
    targets[4] = FakeTarget(id="t4", pos=(1.0, 1.0), asset_class="relay")

    contacts = model.get_contacts(agent_pos=(0.0, 0.0), agent_heading=270.0, targets=targets)
    assert len(contacts) == 5


def test_comms_degraded_drops_contacts():
    model = SensorModel.from_class("relay")
    targets = [FakeTarget(id=f"t{i}", pos=(1.0, 0.0), asset_class="relay") for i in range(20)]
    rng = random.Random(42)
    contacts = model.get_contacts(
        agent_pos=(0.0, 0.0),
        agent_heading=0.0,
        targets=targets,
        comms_quality=0.3,
        rng=rng,
    )
    assert 3 <= len(contacts) <= 17


def test_confidence_reduced_low_comms():
    model = SensorModel.from_class("relay")
    target = FakeTarget(id="t1", pos=(1.0, 0.0), asset_class="relay")
    contacts = model.get_contacts(
        agent_pos=(0.0, 0.0),
        agent_heading=0.0,
        targets=[target],
        comms_quality=0.4,
    )
    assert len(contacts) == 1
    assert contacts[0].confidence == 0.5


def test_from_class_factory():
    model = SensorModel.from_class("observer")
    assert model.range_cells == 12
    assert model.fov_degrees == 45
