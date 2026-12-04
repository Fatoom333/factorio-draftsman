# cargo_landing_pad.py

from draftsman.classes.entity import Entity
from draftsman.classes.mixins import (
    RequestFiltersMixin,
    LogisticModeOfOperationMixin,
    CircuitSplitIOMixin,
    CircuitConnectableMixin,
)

from draftsman.serialization import draftsman_converters
from draftsman.validators import instance_of

from draftsman.data.entities import cargo_landing_pads

import attrs


@attrs.define
class CargoLandingPad(
    RequestFiltersMixin,
    LogisticModeOfOperationMixin,
    CircuitSplitIOMixin,
    CircuitConnectableMixin,
    Entity,
):
    """
    .. versionadded:: 3.0.0 (Factorio 2.0)

    A entity on a surface which recieves cargo from space platforms.
    """

    @property
    def similar_entities(self) -> list[str]:
        return cargo_landing_pads

    # =========================================================================

    set_requests: bool = attrs.field(default=False, validator=instance_of(bool))
    """
    .. serialized::

        This attribute is imported/exported from blueprint strings.

    Whether or not the requests of this landing pad are set by the signals on its
    circuit input wires.

    .. versionadded:: 4.0.0 (Factorio 2.1)
    """

    read_contents: bool = attrs.field(default=True, validator=instance_of(bool))
    """
    .. serialized::

        This attribute is imported/exported from blueprint strings.

    Whether or not to output the contents of this landing pad to its circuit
    output wires.

    .. versionadded:: 4.0.0 (Factorio 2.1)
    """

    # =========================================================================

    __hash__ = Entity.__hash__


draftsman_converters.get_version((2, 0)).add_hook_fns(
    CargoLandingPad,
    lambda _: {
        ("control_behavior", "set_requests"): None,
        ("control_behavior", "read_contents"): None,
    },
)

draftsman_converters.get_version((2, 1)).add_hook_fns(
    CargoLandingPad,
    lambda fields: {
        ("control_behavior", "set_requests"): fields.set_requests.name,
        ("control_behavior", "read_contents"): fields.read_contents.name,
    },
)
