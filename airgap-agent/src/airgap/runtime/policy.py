"""Policy engine: per-role tool allowlist + argument schema validation. Deny by default."""
from __future__ import annotations

from dataclasses import dataclass, field


class PolicyDenied(Exception):
    pass


@dataclass
class ToolSpec:
    name: str
    schema: dict[str, type]            # required argument name -> type
    optional: dict[str, type] = field(default_factory=dict)


@dataclass
class Policy:
    tools: dict[str, ToolSpec]
    roles: dict[str, set[str]]         # role -> allowed tool names

    def check(self, role: str, tool: str, args: dict) -> None:
        if tool not in self.roles.get(role, set()):
            raise PolicyDenied(f"role {role!r} may not call {tool!r}")
        spec = self.tools.get(tool)
        if spec is None:
            raise PolicyDenied(f"unknown tool {tool!r}")
        for k, t in spec.schema.items():
            if k not in args:
                raise PolicyDenied(f"missing argument {k!r}")
            if not isinstance(args[k], t):
                raise PolicyDenied(f"argument {k!r} must be {t.__name__}")
        extra = set(args) - set(spec.schema) - set(spec.optional)
        if extra:
            raise PolicyDenied(f"unexpected arguments: {sorted(extra)}")
