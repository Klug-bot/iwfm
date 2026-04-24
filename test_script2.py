import pytest

def test_exception_matching():
    with pytest.raises(OSError, match="mocked"):
        try:
            raise OSError("mocked")
        except (PermissionError, OSError) as e:
            raise

test_exception_matching()
