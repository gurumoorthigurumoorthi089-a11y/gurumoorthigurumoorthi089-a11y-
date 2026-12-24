from calc import divide

def test_divide():
    assert divide(10, 2) == 5

import pytest

def test_divide_by_zero():
    with pytest.raises(ValueError):
        divide(10, 0)
