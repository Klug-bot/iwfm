# test_gw_well_lay_elev.py 
# Test gw_well_lay_elev function for finding layer elevations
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




def test_gw_well_lay_elev_function_exists():
    '''Test that gw_well_lay_elev function is defined.'''
    from iwfm import gw_well_lay_elev

    assert callable(gw_well_lay_elev)


def test_gw_well_lay_elev_function_signature():
    '''Test that gw_well_lay_elev has correct function signature.'''
    from iwfm import gw_well_lay_elev
    import inspect

    sig = inspect.signature(gw_well_lay_elev)
    params = list(sig.parameters.keys())

    assert 'self' in params
    assert 'd_wellinfo' in params
    assert 'debug' in params


def test_gw_well_lay_elev_imports_idw():
    '''Test that idw function is available in the module.'''
    import sys
    from iwfm import gw_well_lay_elev

    # Get the module where the function is defined
    mod = sys.modules[gw_well_lay_elev.__module__]
    assert hasattr(mod, 'idw')
    assert callable(mod.idw)
