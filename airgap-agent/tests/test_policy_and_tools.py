import pytest
from airgap.runtime.policy import Policy, PolicyDenied, ToolSpec
from airgap.tools.calculator import calculate

POLICY = Policy(
    tools={"calculator": ToolSpec("calculator", {"expression": str})},
    roles={"analyst": {"calculator"}, "guest": set()},
)


def test_allowed():
    POLICY.check("analyst", "calculator", {"expression": "1+1"})


@pytest.mark.parametrize("role,tool,args", [
    ("guest", "calculator", {"expression": "1"}),      # role not allowed
    ("analyst", "shell", {"cmd": "ls"}),               # tool not allowed
    ("analyst", "calculator", {}),                     # missing arg
    ("analyst", "calculator", {"expression": 1}),      # wrong type
    ("analyst", "calculator", {"expression": "1", "x": 2}),  # extra arg
])
def test_denied(role, tool, args):
    with pytest.raises(PolicyDenied):
        POLICY.check(role, tool, args)


def test_calculator():
    assert calculate("(17*23)+5") == 396
    with pytest.raises(ValueError):
        calculate("__import__('os').system('ls')")
