"""Pure unary conversions shared by direct calls and callable adapters."""

from dataclasses import dataclass
from types import MappingProxyType

from .types import INT, STR, Type


@dataclass(frozen=True, slots=True)
class UnaryConversion:
    argument: Type
    result: Type
    expression: str
    callback_argument: str = "v_"

    def emit(self, value: str) -> str:
        return self.expression.format(value)


# Direct calls convert integers according to their inferred type. Generic
# callbacks instead use the runtime overload or a fixed-width base conversion.
UNARY_CONVERSIONS = MappingProxyType(
    {
        "ord": UnaryConversion(STR, INT, "rt::Ord({})"),
        "chr": UnaryConversion(INT, STR, "rt::Chr({})"),
        **{
            name: UnaryConversion(
                INT, STR, f'rt::ToBase({{}}, {base}, "")', "(int64_t)(v_)"
            )
            for name, base in (("bin", 2), ("oct", 8), ("hex", 16))
        },
    }
)
