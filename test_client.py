import pytest
from client import assemble_puzzle

# Prueba para la función assemble_puzzle
@pytest.mark.parametrize("fragments,expected", [
    ({0: "H", 1: "o", 2: "l", 3: "a"}, "Hola"),
    ({2: "l", 0: "H", 3: "a", 1: "o"}, "Hola"),
    ({}, ""),
    ({0: ""}, ""),
])
def test_assemble_puzzle(fragments, expected):
    assert assemble_puzzle(fragments) == expected

