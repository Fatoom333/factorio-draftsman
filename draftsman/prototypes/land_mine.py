# land_mine.py

from draftsman.classes.entity import Entity
from draftsman.classes.mixins import (
    CircuitConditionMixin,
    CircuitEnableMixin,
    CircuitConnectableMixin,
)

from draftsman.serialization import draftsman_converters
from draftsman.signatures import CircuitNetworkSelection
from draftsman.validators import instance_of

from draftsman.data.entities import land_mines

import attrs


@attrs.define
class LandMine(
    CircuitConditionMixin, CircuitEnableMixin, CircuitConnectableMixin, Entity
):
    """
    An entity that explodes when in proximity to another force.
    """

    @property
    def similar_entities(self) -> list[str]:
        return land_mines

    # =========================================================================

    input_networks: CircuitNetworkSelection = attrs.field(
        factory=CircuitNetworkSelection,
        converter=CircuitNetworkSelection.converter,
        validator=instance_of(CircuitNetworkSelection),
    )
    """
    .. serialized::

        This attribute is imported/exported from blueprint strings.

    What wires should be considered for this mine's circuit inputs. A mine has
    no circuit output.

    .. versionadded:: 4.0.0 (Factorio 2.1)
    """

    # =========================================================================

    __hash__ = Entity.__hash__


# TODO: write custom hook that only allows land mines to be circuit connectable post Factorio 2.1


draftsman_converters.get_version((2, 0)).add_hook_fns(
    LandMine,
    lambda _: {("control_behavior", "input_networks"): None},
)

draftsman_converters.get_version((2, 1)).add_hook_fns(
    LandMine,
    lambda fields: {("control_behavior", "input_networks"): fields.input_networks.name},
)
