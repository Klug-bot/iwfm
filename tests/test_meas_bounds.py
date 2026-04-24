# test_meas_bounds.py 
# Test meas_bounds function for calculating observation bounds
# Copyright (C) 2026 University of California
# -----------------------------------------------------------------------------
# This information is free; you can redistribute it and/or modify it
# under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
#
# This work is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# For a copy of the GNU General Public License, write to the Free Software
# Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA 02110-1301, USA.
# -----------------------------------------------------------------------------




def test_meas_bounds_function_exists():
    '''Test that meas_bounds function is defined.'''
    from iwfm.meas_bounds import meas_bounds

    assert callable(meas_bounds)
    assert meas_bounds.__name__ == 'meas_bounds'


def test_meas_bounds_function_signature():
    '''Test that meas_bounds has correct function signature.'''
    from iwfm.meas_bounds import meas_bounds
    import inspect

    sig = inspect.signature(meas_bounds)
    params = list(sig.parameters.keys())

    assert 'gwhyd_obs' in params


def test_meas_bounds_not_implemented():
    '''Test that meas_bounds raises NotImplementedError.'''
    from iwfm.meas_bounds import meas_bounds
    import pytest

    # Create minimal test data
    gwhyd_obs = ['header', 'WELL001 01/01/2020 X Y 100.0']

    with pytest.raises(NotImplementedError) as exc_info:
        meas_bounds(gwhyd_obs)

    assert "meas_bounds() is not implemented yet" in str(exc_info.value)
