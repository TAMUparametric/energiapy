"""Program."""

from __future__ import annotations

from dataclasses import dataclass
from operator import ior
from typing import TYPE_CHECKING

import gana
from gana import I, Prg, inf, sup
from gurobipy import GRB
from highspy import Highs

_GANA_1 = gana.__version__.startswith("1.")

if TYPE_CHECKING:
    from ..model import Model


@dataclass
class Program(Prg):
    """
    The mathematical program of the model.

    :ivar players: Players index set
    :vartype players: I
    :ivar periods: Periods index set
    :vartype periods: I
    :ivar locations: Locations index set
    :vartype locations: I
    :ivar linkages: Linkages index set
    :vartype linkages: I
    :ivar sources: Sources index set
    :vartype sources: I
    :ivar sinks: Sinks index set
    :vartype sinks: I
    :ivar spaces: Spaces index set
    :vartype spaces: I
    :ivar currencies: Currencies index set
    :vartype currencies: I
    :ivar envs: Environments index set
    :vartype envs: I
    :ivar socs: Societies index set
    :vartype socs: I
    :ivar ecos: Ecosystems index set
    :vartype ecos: I
    :ivar resources: Resources index set
    :vartype resources: I
    :ivar lands: Lands index set
    :vartype lands: I
    :ivar materials: Materials index set
    :vartype materials: I
    :ivar processes: Processes index set
    :vartype processes: I
    :ivar storages: Storages index set
    :vartype storages: I
    :ivar transits: Transits index set
    :vartype transits: I
    :ivar states: States index set
    :vartype states: I
    :ivar controls: Decisions index set
    :vartype controls: I
    :ivar streams: Streams index set
    :vartype streams: I
    :ivar consequences: Consequences index set
    :vartype consequences: I

    .. note::
        - all the index sets are generated post initialization
    """

    model: Model | None = None

    def __post_init__(self):
        """Initialize the Gana program and give it the associated model's name."""
        Prg.__post_init__(self)

        # Component Index Sets
        self.name = f"Program({self.model})"

        if _GANA_1:
            self.status = None
            self._objective_values: dict[int, float] = {}

    def _extend_family(self, name, incoming):
        """Add coordinates to the collection or variable owned by this program."""
        existing = getattr(self, name, None)
        if existing is not None and not _GANA_1:
            incoming = ior(existing, incoming)
        setattr(self, name, incoming)

    def _update_constraint(self, name, constraint):
        """Replace the complete equation after incorporating another term."""
        if _GANA_1:
            setattr(self, name, constraint)
            return
        previous = getattr(self, "overwrite", False)
        try:
            self.overwrite = True
            setattr(self, name, constraint)
        finally:
            self.overwrite = previous

    def _set_objective(self, name, expression, *, maximize):
        """Preserve the sense before Gana 1 converts a maximum to a minimum."""
        objective = sup(expression) if maximize else inf(expression)
        if _GANA_1:
            vars(objective)["sense"] = "max" if maximize else "min"
        setattr(self, name, objective)

    if _GANA_1:
        # Gana 2 records declared values and the last attempt's status itself.
        def _birth_solution(self, record=None):
            """Keep solved and imported values, including positional JSON results."""
            number = self.n_solutions
            super()._birth_solution(record)
            self.status = (
                record["status"]
                if isinstance(record, dict)
                else getattr(record, "status", None)
            )
            objective = self.active_objective
            value = getattr(objective, "X", None)
            if value is not None:
                maximize = getattr(objective, "sense", "min") == "max"
                self._objective_values[number] = -value if maximize else value

        def opt(self, using="highs", *, mps=True):
            """Keep the last attempt separate from earlier successful results."""
            del mps  # Gana 1 always retains the MPS file and solver column names.
            self.status = "error"
            result = super().opt(using=using)
            if self.status == "error":
                solver = self.formulation
                if isinstance(solver, Highs):
                    status = solver.getModelStatus()
                    self.status = solver.modelStatusToString(status).lower()
                elif using == "gurobi":
                    self.status = {
                        GRB.INFEASIBLE: "infeasible",
                        GRB.UNBOUNDED: "unbounded",
                        GRB.INF_OR_UNBD: "unbounded_or_infeasible",
                    }.get(getattr(solver, "Status", -1), "no_solution")
            return result

        def obj(self, n_sol: int | None = None):
            """Return the latest successful declared value or a selected result."""
            if n_sol is None:
                return next(reversed(self._objective_values.values()), None)
            return self._objective_values.get(n_sol)

    def __getattr__(self, item):
        """Create a mutable index for a recognized model collection on first access."""
        if self.model is not None and item in self.model.ancestry:
            index = I(mutable=True)
            setattr(self, item, index)
            return index
        message = f"{self} has no '{item}'"
        raise AttributeError(message)
