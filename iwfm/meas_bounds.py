# meas_bounds.py
# determine upper and lower bounds of a list of values
# Copyright (C) 2020-2026 University of California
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

# ** in development **


def meas_bounds(gwhyd_obs):
    ''' meas_bounds() - Determine the earliest and latest measurement dates 
        for a group of head observations in a linear list gwhyd_obs

    Parameters
    ----------
    gwhyd_obs : str
        observation file name
        format:       ' well_name              MM/DD/YYYY   HH:MM:SS   head_obs'
        example line: ' 11N19W05Q001S          01/28/1987   00:00:00   108.530'

    Returns
    -------
    nothing (yet)

    '''

    raise NotImplementedError(
        "meas_bounds() is not implemented yet. It requires deeper architectural "
        "changes or significant code additions to be fully functional."
    )
