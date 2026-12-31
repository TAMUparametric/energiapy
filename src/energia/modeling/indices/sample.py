"""Sample of an Aspect."""

from __future__ import annotations

import logging
from dataclasses import fields
from functools import cached_property
from itertools import chain
from math import isfinite, prod
from numbers import Real
from typing import TYPE_CHECKING, Literal, Self

from gana import I as Idx
from gana import P, V, sigma

from ..._core._hash import _Hash
from ..._core._periods import declared_scale, period_blocks, selected_positions
from ...plotting import QuantityPlots
from ...utils.dictionary import merge_trees
from ..constraints.bind import Bind
from ..parameters._coefficients import reject_units

logger = logging.getLogger("energia")


if TYPE_CHECKING:
    from collections.abc import Iterable

    from gana import Prg
    from gana.sets.constraint import C
    from gana.sets.function import F

    from ..._core._component import _Component
    from ..._core._x import _X
    from ..variables.aspect import Aspect
    from .domain import Domain


# ------------------------------------------------------------------------------
# Sample is the primary constraint generator
# These are essentially a variable waiting to be bound
# ------------------------------------------------------------------------------


class Sample(_Hash, QuantityPlots):
    """
    Select a modeling aspect over a domain.

    :param aspect: Quantity to select, such as operation or capacity.
    :type aspect: Aspect
    :param domain: Indices over which the aspect is defined.
    :type domain: Domain
    :param timed: Whether the selection specifies a time scale.
    :type timed: bool
    :param spaced: Whether the selection specifies a spatial index.
    :type spaced: bool
    :param report: Whether to include a binary reporting variable.
    :type report: bool

    :ivar hasinc: Whether the sample has an incidental term.
    :vartype hasinc: bool
    :ivar nominal: Multiplier for the input profile, if supplied.
    :vartype nominal: float | None
    :ivar norm: Whether to normalize the profile before scaling it.
    :vartype norm: bool
    :ivar parameter: Input used to infer the time scale.
    :ivar length: Period count supplied for time matching.
    :vartype length: int | None
    """

    def __init__(
        self,
        aspect: Aspect,
        domain: Domain,
        timed: bool = False,
        spaced: bool = False,
        report: bool = False,
    ):
        """Register an aspect selection on its domain and initialize its binding state."""
        self.aspect = aspect
        self.domain = domain
        self.timed = timed
        self.spaced = spaced
        self.report = report

        self._handshake()
        # Binding can fill in time and space. Keep the original selection as the key.
        _ = self._selection

        # if incidental calculation is generated
        self.hasinc: bool = False
        # if nominal is provided
        # and multiplied by the nominal value
        self.nominal: float | None = None
        # the input argument is normalized if True
        self.norm: bool = False
        # parameter and length
        self.parameter: P | None = None
        self.length: int = 0

        # the bound is set for all indices
        self._forall: list[_X] = []

    @property
    def of(self) -> Self | None:
        """Sample being calculated."""
        return self.domain.samples[0] if self.domain.samples else None

    @cached_property
    def _selection(self) -> tuple:
        """Aspect and explicitly selected domain indices, including nested samples."""
        domain = self.domain
        indices = tuple(
            (field.name, str(index))
            for field in fields(domain)
            if field.name != "samples"
            and (index := getattr(domain, field.name)) is not None
        )
        period_slice = domain.periods.slice if domain.periods is not None else None
        nested = tuple(sample._selection for sample in domain.samples)
        return self.aspect.name, indices, period_slice, nested

    @cached_property
    def name(self) -> str:
        """Name of the constraint."""
        # can have a sample without aspect or primary
        # safe to cache
        return f"{self.domain.primary}.{self.aspect.name}"

    @property
    def index(self) -> list[_Component]:
        """_Index."""
        return self.domain.index

    @property
    def index_short(self) -> list[_X | Sample]:
        """Short Index."""
        return self.domain.index_short

    @cached_property
    def I(self) -> Idx:  # noqa: E743, RUF100 -- public Gana index
        """Return the Gana index set for this component."""
        return self.domain.I

    @property
    def x(self) -> Self:
        """Binary Reporting Variable."""
        self.report = True
        return self

    @property
    def add(self) -> Self:
        """Positive Control Response."""
        return self.aspect.add(*self.index)

    @property
    def sub(self) -> Self:
        """Negative Control Response."""
        return self.aspect.sub(*self.index)

    def _explicit_domain(self) -> bool:
        """A passive selection cannot fill defaults or bind dependent samples."""
        domain = self.domain
        return (
            domain.periods is not None
            and domain.space is not None
            and not domain.lag
            and not domain.samples
        )

    def __gana__(self) -> V:
        """Select an existing family without resolving defaults or creating rows."""
        name = ("x_" if self.report else "") + self.aspect.name
        family = vars(self.program).get(name)
        error = "Supply an already bound sample with explicit site or link and periods."
        domain = self.domain
        periods = domain.periods
        if not isinstance(family, V) or not self._explicit_domain():
            raise ValueError(error)
        if periods.parent is not None:
            selected_positions(periods)
        # Domain.I is cached. Resolve it on a temporary domain even on failure.
        domain = domain.edit({"periods": declared_scale(periods)})
        selection = family(*domain.I, make_new=True)
        if len(selection) == 0 or any(member is None for member in selection):
            raise ValueError(error)
        return self._project(selection) if periods.parent is not None else selection

    @property
    def F(self):
        """Function."""
        return self.X(1) if self.report else self.V(1)

    @property
    def constraints(self):
        """Constraints."""
        return self.aspect.constraints

    @cached_property
    def space(self):
        """Use the network when the selection omits a spatial index."""
        if not self.spaced:
            # if spatial index is not explicity given
            # default to the network
            self.domain.location = self.aspect.network

        return self.domain.location

    @cached_property
    def time(self):
        """
        Matches an appropriate temporal scale.

        Sets domain.periods if needed and
        returns domain.periods
        """
        if not self.timed:
            self.domain.periods = self._match_time()
        return self.domain.periods

    def _match_time(self):
        """Matches an appropriate temporal scale."""
        if isinstance(self.parameter, list):
            # if list is given, find using length of the list
            if self.domain.modes is not None:
                return self.aspect.time.find(
                    len(self.parameter) / len(self.domain.modes),
                )
            return self.aspect.time.find(len(self.parameter))

        if isinstance(self.length, int):
            # if length is given, use it directly
            return self.aspect.time.find(self.length)
        # else the size of parameter set is exactly one
        # or nothing is given, meaning the variable is not time dependent
        # thus, index by horizon
        return self.aspect.horizon

    def _handshake(self):
        """Take what is needed."""
        self.model = self.aspect.model
        self.program = self.model.program
        self.balances = self.model.balances
        # if the aspect is bound (operate for example)
        self.bound = self.aspect.bound

    def _inform(self):
        """Informs the aspect and domain about the sample."""
        # updated the indices
        # we can be confident that the self.I is unique
        # because of the check above
        self.aspect.indices.append(self.I)

        # this updates the balanced dictionary, by adding the commodity as a key

        if self.domain.commodity and not self.domain.lag:
            _ = self.balances[self.domain.commodity][self.domain.space][
                self.domain.time
            ]

        # this lets all self.I elements in the domain know
        # that the aspect was sampled
        self.domain.inform_components_of_domain(self.aspect)

        # ------Update the disposition ---------------

        # get the primary component
        # update the disposition dictionary
        self.model.dispositions = merge_trees(
            self.model.dispositions,
            {self.aspect: self.domain.tree},
        )
        # for the same aspect, map variables with higher order indices
        # to variables with lower order indices
        self.aspect.update(self.domain)

        self.aspect.domains.append(self.domain)

    # ---------------------------------------------------------------------------
    #               Preparation and Additional Args
    # ---------------------------------------------------------------------------

    def prep(self, nominal: float = 1, norm: bool = True) -> Self:
        """
        Nominal value.

        :param nominal: If the input argument (bounds) are to be scaled, defaults to 1
        :type nominal: float, optional
        :param norm: If the input argument (bounds) are normalized, defaults to True
        :type norm: bool, optional
        """
        reject_units(nominal)
        self.nominal = nominal
        self.norm = norm
        return self

    def forall(self, index) -> Self:
        """Returns the function at the given index."""
        self._forall = index
        return self

    # ---------------------------------------------------------------------------
    #               Variable Birthing
    # ---------------------------------------------------------------------------

    def _init_V(
        self,
        parameter: float | list[float] | None = None,
        length: int | None = None,
    ):
        """Initialize making a variable."""
        self.parameter = parameter
        self.length = length

        if self.domain.primary not in self.aspect.bound_spaces:
            self.aspect.bound_spaces[self.domain.primary] = {
                rel: [] for rel in ["ub", "lb", "eq"]
            }

        # Sample will figure these out if needed
        _ = self.time
        _ = self.space

    @property
    def _full_sample(self):
        """Resolve the modeled domain before projecting selected periods."""
        periods = self.domain.periods
        if periods is None or periods.parent is None:
            return self
        selected_positions(periods)
        _ = self.space
        domain = self.domain.edit({"periods": declared_scale(periods)})
        return self.aspect(domain=domain, report=self.report)

    def _project(self, variable):
        """Restrict only shared time axes, including those of a coarser capacity."""
        if not isinstance(variable, V):
            return variable
        periods = self.domain.periods
        selected = {
            id(axis): view
            for axis, view in zip(declared_scale(periods).I, periods.I, strict=True)
        }
        return variable(*(selected.get(id(axis), axis) for axis in variable.index))

    def V(
        self,
        parameter: float | list[float] | None = None,
        length: int | None = None,
    ) -> V:
        """
        Return the Gana variable indexed by the sample's domain.

        An explicit time scale takes precedence. Otherwise, Energia matches
        the number of periods to the input list or the supplied length.
        With neither, the sample uses the horizon. The default location is
        the network.

        :param parameter: For a list, use its length to infer the period count.
            With operating modes, divide this length by the number of modes.
        :type parameter: float | list[float] | None
        :param length: Period count to use in the absence of a list.
        :type length: int | None
        """
        self._init_V(parameter, length)
        full = self._full_sample
        if full is not self:
            return self._project(full.V(parameter, length))

        # with lag it is assumed that the variable of which this is a lagged subset is
        # already defined
        # for example, if opr_t = opr_t-1 + x_t, then opr_t is already defined
        if self.domain.lag:
            return self.Vlag()

        # the reason we check by string is that:
        # some variables can serve as indices, a normal check ends by
        # creating a constraint variable == variable

        # TODO: run this check for all V types.
        # TODO: Will require separate aspect.indices lists

        if str(self.I) not in [str(i) for i in self.aspect.indices]:
            # if a variable has not been created for the self.I
            # create a variable
            # all energia variables are mutable by default
            self.program.extend_family(
                self.aspect.name,
                V(*self.I, mutable=True, ltx=self.aspect.latex),
            )
            self._inform()

        return getattr(self.program, self.aspect.name)(*self.I)

    def Vinc(
        self,
        parameters: float | list | None = None,
        length: int | None = None,
    ) -> V:
        """
        Returns the incidental variable.

        :param parameters: the parameter/parameter set. Defaults to None.
        :type parameters: float | list, optional
        :param length: length of the parameter set. Defaults to None.
        :type length: int, optional

        :returns: the incidental variable
        :rtype: V
        """
        self._init_V(parameters, length)
        full = self._full_sample
        if full is not self:
            self.hasinc = True
            return self._project(full.Vinc(parameters, length))

        if self.domain.lag:
            return self.Vlag()

        self.hasinc = True

        # if incidental calculation is needed
        # incidental calculations do not scale with variable value
        # rather, they are incurred if the reporting binary = 1
        # see the equations below:
        #   calc_total = calc + calc_incidental
        #   calc = v * param
        #   calc_incidental = v_reporting * param_incidental
        # named with a superscript inc
        ltx = (
            self.aspect.latex + r"^{inc}"
            if self.aspect.latex
            else self.aspect.name + r"^{inc}"
        )

        # create an incidental variable (continuous)
        self.program.extend_family(
            f"{self.aspect.name}_incidental",
            V(*self.I, mutable=True, ltx=ltx),
        )
        return getattr(self.program, f"{self.aspect.name}_incidental")(*self.I)

    def Vb(self) -> V:
        r"""
        Bound Variable.

        These apply when there are multiple levels of variable-making
        Endogenous bounds apply, i.e.

        :returns: the bound variable
        :rtype: V

        .. math::
           \mathbf{v}_{\dots, t^{+}} <= {\theta}_{\dots, t^{+}} \cdot \mathbf{v}_{\dots, t^{-}}

        where :
        - :math:`\mathbf{v}` is the variable
        - :math:`\theta` is the parameter set
        - :math:`t^{i}` are bespoke discretizations of the horizon
        - :math:`i \in \{-, +\}` are variable-making levels
        """
        full = self._full_sample
        if full is not self:
            return self._project(full.Vb())

        bound_aspect = getattr(self.model, self.aspect.bound)

        if bound_aspect not in self.model.dispositions:
            return 1

        if (
            self.domain.space
            not in self.model.dispositions[bound_aspect][self.domain.primary]
        ):
            # if the bound variable has not been defined at the given space
            logger.info(
                "Aspect (%s) not defined at %s, a variable will be created assuming %s as the temporal index",
                bound_aspect,
                self.domain.space,
                self.model.horizon,
            )

            domain = self.domain.edit({"periods": self.model.horizon})

        else:
            # if the bound variable has been defined for the given space
            times = self.model.dispositions[bound_aspect][self.domain.primary][
                self.domain.space
            ]
            time = max(list(times))
            if time >= self.domain.periods:
                domain = self.domain.edit({"periods": time})
            else:
                # this is if the binding variable has a sparser temporal index compared to time
                message = (
                    f"Incompatible temporal indices: {bound_aspect} defined in time {time} and {self.aspect} defined in time {self.domain.periods}\n"
                    f"Binding variable ({bound_aspect}) cannot have a denser discretization than variable being bound ({self.aspect})"
                )
                raise ValueError(message)
        return bound_aspect(domain=domain).V()

    def X(
        self,
        parameters: float | list[float] | None = None,
        length: int | None = None,
    ) -> V:
        r"""
        Binary Reporting Variable.

        These report whether a variable has been made or not
        Also useful to make the variable space semi-continuous

        .. math::
              \mathbf{v}_{\dots, t} <= {\theta}_{\dots, t} \cdot \mathbf{x}_{\dots, t}

        where :
            - :math:`\mathbf{v}` is the variable
            - :math:`\mathbf{x}` is the binary reporting variable
            - :math:`\theta` is the parameter set
            - :math:`t` some bespoke discretization of the horizon
        """
        self._init_V(parameters, length)
        full = self._full_sample
        if full is not self:
            return self._project(full.X(parameters, length))

        if self.domain.lag:
            return self.Vlag()

        # these are basically named using a breve over the variable name or latex name

        if self.aspect.latex:
            ltx = r"{\breve{" + self.aspect.latex + r"}}"
        else:
            ltx = r"{\breve{" + self.aspect.name + r"}}"
        # create a binary variable
        self.program.extend_family(
            f"x_{self.aspect.name}",
            V(
                *self.I,
                mutable=True,
                ltx=ltx,
                bnr=True,
            ),
        )
        v_rpt = getattr(self.program, f"x_{self.aspect.name}")
        self.aspect.reporting = v_rpt
        return v_rpt(*self.I)

    def Vlag(self):
        """Handles lagged domains."""
        # with lag it is assumed that the variable of which this is a lagged subset is
        # already defined
        # for example, if opr_t = opr_t-1 + x_t, then opr_t is already defined
        try:
            return getattr(self.program, self.aspect.name)(*self.domain.I)

        except AttributeError:
            _ = self >= 0
            return getattr(self.program, self.aspect.name)(*self.domain.I)

        except KeyError:
            # the variable has not been defined yet
            lag = self.domain.lag
            self.domain = self.domain.edit(
                {"lag": None, "periods": self.domain.lag.of},
            )
            args = (self.parameter, self.length)

            if self.hasinc:
                _ = self.Vinc(*args)

            if self.report:
                _ = self.X(*args)

            else:
                _ = self.V(*args)

            self.domain = self.domain.edit({"lag": lag, "periods": None})
            return getattr(self.program, self.aspect.name)(*self.domain.I)

    # ---------------------------------------------------------------------------
    #               Optimization and Evaluation
    # ---------------------------------------------------------------------------

    def weighted_sum(self, weights: Iterable[float] | None = None) -> F:
        """
        Build a scalar Gana expression for a representative-period total.

        :param weights: Finite, nonnegative occurrence counts in model time
            index order, one per selected time coordinate. By default each
            uses the selected scale's ``Periods.weight``. The counts apply
            across the other indices in the selection.
        :returns: The weighted sum of the selected variable values.
        :raises ValueError: If the selection is lagged or the counts are invalid.

        .. admonition:: Example

            .. code-block:: python

                from energia import Model, Periods, Process
                from gana import inf

                model = Model()
                model.horizon_period = Periods()
                model.day = model.horizon_period / 2
                model.plant = Process()
                dispatch = model.plant.operate(model.day)
                dispatch == [10, 20]
                model.program.total = inf(dispatch.weighted_sum([3, 1]))
                model.program.opt()
                assert model.program.obj() == 50
        """
        if self.domain.lag is not None:
            message = "Occurrence weights apply to a period selection without a lag"
            raise ValueError(message)

        periods = self.domain.periods
        if periods is None:
            periods = self.model.horizon
        index = periods.I
        time_indices = index if isinstance(index, tuple) else (index,)
        size = prod(map(len, time_indices))
        counts = [periods.weight] * size if weights is None else list(weights)
        if len(counts) != size:
            message = f"Expected {size} occurrence weights for {periods}"
            raise ValueError(message)
        if not all(isinstance(n, Real) and isfinite(n) and n >= 0 for n in counts):
            message = "Occurrence weights must be finite, nonnegative numbers"
            raise ValueError(message)

        return self._sum_with_time_weights(time_indices, counts)

    def _sum_with_time_weights(
        self,
        time_indices: tuple[Idx, ...],
        counts: list[float],
    ) -> F:
        """Align counts to time before reducing all selected values."""
        variable = self.F
        indices = tuple(variable.index)
        start = indices.index(time_indices[0])
        stop = start + len(time_indices)
        outer = prod(map(len, indices[:start]))
        inner = prod(map(len, indices[stop:]))
        coefficients = [count for count in counts for _ in range(inner)] * outer
        return sigma(P(*indices, _=coefficients) * variable)

    def obj(self, maximize: bool = False):
        """
        Set the objective to the sum of the selected entries.

        Include the corresponding incidental terms when present.

        :param maximize: Set to ``True`` to maximize the sum. The default is minimization.
        :type maximize: bool
        """
        if not self.timed:
            # if the temporal index is not passed
            self.domain.periods = self.model.horizon
        if not self.spaced:
            # if the spatial index is not passed
            self.domain.location = self.model.network

        # consider all of self.domain
        v = self.V()

        if len(v) == 1:
            _obj = v
        else:
            _obj = sigma(v)

        if self.hasinc:
            # if there is an incidental variable
            # the incidental variable is added to the objective
            v_inc = self.Vinc()
            if len(v_inc) == 1:
                _obj += v_inc
            else:
                _obj += sigma(v_inc)

        name = f"max{self.aspect.name})" if maximize else f"min({self.aspect.name})"
        self.program.set_objective(name, _obj, maximize=maximize)

        self.program.renumber()

    def opt(
        self,
        maximize: bool = False,
        *,
        using: Literal["highs", "gurobi"] = "highs",
    ) -> None:
        """Set the sample objective and optimize it with HiGHS by default."""
        self.obj(maximize)
        self.program.opt(using=using)

    def bounds(self):
        """
        Return the minimum and maximum of the selected sum.

        :raises RuntimeError: If either solve fails to prove a fresh optimum.
        """
        program = self.program

        def endpoint(*, maximize):
            number = program.n_solutions
            self.opt(maximize=maximize)
            if program.status != "optimal" or program.n_solutions != number + 1:
                message = f"Cannot certify bound ({program.status})"
                raise RuntimeError(message)
            return program.obj(n_sol=number)

        return endpoint(maximize=False), endpoint(maximize=True)

    def eval(self, *values: float):
        """
        Evaluate the variable using parametric variable values.

        :param values: values for the parametric variables
        :type values: float
        """
        return self.V().eval(*values)

    # ---------------------------------------------------------------------------
    #               Illustration and Output
    # ---------------------------------------------------------------------------

    def output(self, aslist: bool = False, asdict: bool = False, compare: bool = False):
        """
        Solution.

        :param aslist: Returns the solution as list, otherwise as a variable
        :type aslist: bool, optional
        :param asdict: Returns the solution as dict, otherwise as a variable
        :type asdict: bool, optional
        :param compare: If True, compares the solutions across multiple solves
        :type compare: bool, optional
        """
        periods = self.domain.periods
        if periods is None or periods.parent is None:
            return self.V().output(aslist=aslist, asdict=asdict, compare=compare)

        results = [
            sample.V().output(aslist=aslist, asdict=asdict, compare=compare)
            for _, sample in period_blocks(self)
        ]
        if compare:
            return None
        if aslist:
            return list(chain.from_iterable(results))
        if asdict:
            return {key: value for result in results for key, value in result.items()}
        return None

    def show(self, descriptive=False):
        """Pretty print constraints."""
        for c in (
            set(chain.from_iterable(i.constraints for i in self.index))
            & self.aspect.constraints
        ):
            cons: C = getattr(self.program, c)
            cons.show(descriptive)

    # ---------------------------------------------------------------------------
    #               Dunders
    # ---------------------------------------------------------------------------

    def __getattr__(self, other):
        """Apply the named model aspect to this sample."""
        aspect = getattr(self.model, other)
        return aspect(self)

    def __le__(self, other):
        """
        Bind this sample to an upper limit.

        .. admonition:: Example

            .. code-block:: python

                from energia import Location, Model, Periods, Process

                m = Model()
                m.site, m.hour, m.boiler = Location(), Periods(), Process()
                m.boiler.operate(m.site, m.hour) <= 12
                assert m.scenario[m.operate][m.boiler][m.site][m.hour]["ub"] == 12
        """
        reject_units(other)
        Bind(sample=self, parameter=other, leq=True, forall=self._forall)

    def __ge__(self, other):
        """Bind a lower limit, declaring the variable for a nonnegative sample bounded at zero."""
        reject_units(other)
        if self.aspect.nn and isinstance(other, (int, float)) and other == 0:
            # if a zero lower bound is given
            # just declare the variable
            # it will be non-negative by default
            # and will begin a commodity balance
            self._full_sample.V()
        else:
            Bind(sample=self, parameter=other, geq=True, forall=self._forall)

    def __hash__(self):
        """Hash the model identity together with the selected indices."""
        return hash((id(self.model), self._selection))

    def __eq__(self, other):
        """Compare sample selections, declare a variable with True, or bind an equality."""
        reject_units(other)
        if other is True:
            # if a truth value is give
            # just declare the variable
            # it will be non-negative by default
            # and will begin a commodity balance
            self._full_sample.V()

        elif isinstance(other, Sample):
            return self.model is other.model and self._selection == other._selection

        else:
            if callable(self.of):
                _ = self.of(*self.domain.index_primary[1:]) >= 0
            Bind(sample=self, parameter=other, eq=True, forall=self._forall)
        return None

    def __gt__(self, other):
        """Translate a strict lower bound into the model's inclusive lower bound."""
        logger.info(
            "Bind %s > %s is being written as %s >= %s",
            self,
            other,
            self,
            other,
        )
        _ = self >= other

    def __lt__(self, other):
        """Translate a strict upper bound into the model's inclusive upper bound."""
        logger.info(
            "Bind %s < %s is being written as %s <= %s",
            self,
            other,
            self,
            other,
        )
        _ = self <= other

    def __call__(self, *index) -> Sample:
        """Extend the aspect selection with additional indices, preserving reporting mode."""
        return self.aspect(*self.domain.index_short, *index, report=self.report)

    def __getitem__(self, calculate: Sample):
        """Select an indexed function or evaluate another sample on the same space and time."""
        if isinstance(calculate, int):
            f = self.F(self.F.index[calculate])
            f.report = self.report
            return f
        return calculate(self(), *self.domain.index_spatiotemporal)

    def __add__(self, other: Self | FuncOfSamples | int | float) -> FuncOfSamples:
        """Build the sum of the modeled expression and a number or another expression."""
        if isinstance(other, (int, float)):
            return FuncOfSamples(F=self.F + other, program=self.program)
        reject_units(other)
        return FuncOfSamples(F=self.F + other.F, program=self.program)

    def __radd__(self, other: object):
        """Add a scalar, preserving the original expression for sum's zero start."""
        if not isinstance(other, (int, float)):
            reject_units(other)
            return NotImplemented
        return self if other == 0 else self + other

    def __sub__(self, other: Self | FuncOfSamples):
        """Subtract a number or another modeled expression."""
        if isinstance(other, (int, float)):
            return FuncOfSamples(F=self.F - other, program=self.program)
        reject_units(other)
        return FuncOfSamples(F=self.F - other.F, program=self.program)

    def __rsub__(self, other: int | float):
        """Subtract the modeled expression from a numeric left operand."""
        reject_units(other)
        return FuncOfSamples(F=other - self.F, program=self.program)

    def __mul__(self, other: Self | FuncOfSamples | int | float) -> FuncOfSamples:
        """Scale by a number or multiply the two modeled functions."""
        if isinstance(other, (int, float)):
            return _scale(self, other)
        reject_units(other)
        return FuncOfSamples(F=self.F * other.F, program=self.program)

    def __rmul__(self, other: int | float) -> FuncOfSamples:
        """Scale the modeled expression by a numeric left operand."""
        return _scale(self, other)


def _scale(expression: Sample | FuncOfSamples, scalar: int | float) -> FuncOfSamples:
    """Preserve indexed rows even when Gana 1.9 collapses a zero product."""
    reject_units(scalar)
    f = expression.F
    product = scalar * f
    if scalar == 0 and isinstance(product, (int, float)):
        product = f - f
    return FuncOfSamples(F=product, program=expression.program)


class FuncOfSamples:
    """
    Some Function of Samples.

    This is used to bind a function of variables to a given parameter (set)
    """

    def __init__(self, F: F, program: Prg):
        """Associate the combined Gana function with the program that owns its constraints."""
        self.program = program
        self.F = F

    def __gana__(self) -> F:
        """Expose the existing expression without registering a comparison."""
        return self.F

    def __add__(self, other: Self | Sample | int | float) -> FuncOfSamples:
        """Build the sum of the modeled expression and a number or another expression."""
        if isinstance(other, (int, float)):
            return FuncOfSamples(F=self.F + other, program=self.program)
        reject_units(other)
        return FuncOfSamples(F=self.F + other.F, program=self.program)

    def __radd__(self, other: object):
        """Add a scalar, preserving the original expression for sum's zero start."""
        if not isinstance(other, (int, float)):
            reject_units(other)
            return NotImplemented
        return self if other == 0 else self + other

    def __sub__(self, other: Self | Sample):
        """Subtract a number or another modeled expression."""
        if isinstance(other, (int, float)):
            return FuncOfSamples(F=self.F - other, program=self.program)
        reject_units(other)
        return FuncOfSamples(F=self.F - other.F, program=self.program)

    def __rsub__(self, other: int | float):
        """Subtract the modeled expression from a numeric left operand."""
        reject_units(other)
        return FuncOfSamples(F=other - self.F, program=self.program)

    def __mul__(self, other: Self | Sample | int | float) -> FuncOfSamples:
        """Scale by a number or multiply the two modeled functions."""
        if isinstance(other, (int, float)):
            return _scale(self, other)
        reject_units(other)
        return FuncOfSamples(F=self.F * other.F, program=self.program)

    def __rmul__(self, other: int | float) -> FuncOfSamples:
        """Scale the modeled expression by a numeric left operand."""
        return _scale(self, other)

    def _register(self, relation: str, constraint: C) -> C:
        """Keep distinct declarations when Gana omits coordinates from a name."""
        base = f"{relation}_{self.F.name}"
        name = base
        number = len(self.program.constraint_sets)
        while name in vars(self.program):
            number += 1
            name = f"{base}_{number}"
        setattr(self.program, name, constraint)
        return constraint

    def __eq__(self, other):
        """Register and return an equality constraint on the combined expression."""
        reject_units(other)
        return self._register("eq", self.F == other)

    def __le__(self, other):
        """Register and return an upper-bound constraint on the combined expression."""
        reject_units(other)
        return self._register("le", self.F <= other)

    def __ge__(self, other):
        """Register and return a lower-bound constraint on the combined expression."""
        reject_units(other)
        return self._register("ge", self.F >= other)

    def opt(
        self,
        maximize: bool = False,
        *,
        using: Literal["highs", "gurobi"] = "highs",
    ) -> None:
        """Optimize the combined expression with HiGHS by default."""
        name = f"max_{self.F.name}" if maximize else f"min_{self.F.name}"
        self.program.set_objective(name, self.F, maximize=maximize)
        self.program.opt(using=using)
