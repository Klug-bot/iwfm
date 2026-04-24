# iwfm_sub_sim.py  - Read in a list of element pairs for a submodel.
# Use existing model Elements, Nodes, Stream specification and stratigraphy files
# to produce new preprocessor files for the submodel and a list of model node pairs
# Copyright (C) 2018-2026 University of California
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


from iwfm.debug.logger_setup import logger


def iwfm_sub_sim(in_sim_file, elem_pairs_file, out_base_name, verbose=False, debug=False):
    '''iwfm_sub_sim.py - Read in a list of element pairs for a submodel.
    Use existing model Elements, Nodes, Stream specification and stratigraphy
    files to produce new preprocessor files for the submodel and a list of
    model node pairs

    *** INCOMPLETE - UNDER DEVELOPMENT ***

    Parameters
    ----------
    in_sim_file : str
        name of existing simulation main input file

    elem_pairs_file : str
        name of file listing elements of existing nmodel and submodel

    out_base_name : str
        root of submodel output file names

    verbose : bool, default=False
        turn command-line output on or off

    debug : bool, default=False
        turn debugging output on or off

    Returns:
      # -- to be determined --

    TODO:
      - test for geopandas dataframe pickle file, create from node_coords if not present, error if no source
      - process Lake files

    '''
    import iwfm
    import iwfm.gis as gis
    import pickle
    from pathlib import Path

    # -- get list of file names from preprocessor input file
    sim_files, have_lake = iwfm.iwfm_read_sim_file(in_sim_file)
    if verbose:
        print(f'  Read simulation file {in_sim_file}')

    # -- resolve relative paths in sim_files to absolute paths
    sim_base_path = Path(in_sim_file).resolve().parent
    for key in sim_files:
        if isinstance(sim_files[key], str) and key.endswith('_file'):
            # Convert Windows backslashes and resolve relative to simulation file directory
            sim_files[key] = str(sim_base_path / sim_files[key].replace('\\', '/'))

    # -- verify that required input files exist
    import os
    import sys
    missing_files = []
    required_files = ['gw_file', 'swshed_file', 'unsat_file']

    for key in required_files:
        if key not in sim_files:
            missing_files.append(f'  - {key}: Not specified in simulation input file')
        elif not os.path.exists(sim_files[key]):
            missing_files.append(f'  - {key}: {sim_files[key]}')

    if missing_files:
        missing_list = '\n'.join(missing_files)
        message = (
            f'Required input file(s) not found:\n{missing_list}\n'
            f'Please check:\n'
            f'  1. The simulation input file contains correct file paths\n'
            f'  2. All referenced files exist at the specified locations\n'
            f'  3. File paths are correct relative to the simulation input file location\n'
            f'Simulation file location: {sim_base_path}'
        )
        logger.error(message)
        raise FileNotFoundError(message)

    # -- create list of new file names
    sim_files_new = iwfm.new_sim_files(out_base_name)

    # Read information from previous dump or reconstruct from preprocessor text files
    try:
        with open(out_base_name + '_elems.bin', 'rb') as f:
            elem_list = pickle.load(f)
        logger.debug(f'Loaded pickle file {out_base_name}_elems.bin')
    except (pickle.UnpicklingError, OSError):
        logger.warning(f'Failed to load pickle file {out_base_name}_elems.bin. Attempting to reconstruct from {elem_pairs_file}...')
        try:
            elem_list, _, _, _ = iwfm.get_elem_list(elem_pairs_file)
            logger.debug(f'Reconstructed elem_list from {elem_pairs_file}')
        except Exception as e:
            logger.error(f'Failed to reconstruct elements from {elem_pairs_file}: {e}')
            raise FileNotFoundError(f'Missing {out_base_name}_elems.bin and failed to reconstruct from {elem_pairs_file}')

    try:
        with open(out_base_name + '_nodes.bin', 'rb') as f:
            node_list = pickle.load(f)
        logger.debug(f'Loaded pickle file {out_base_name}_nodes.bin')
    except (pickle.UnpicklingError, OSError):
        node_file = out_base_name + '_Nodes.dat'
        logger.warning(f'Failed to load pickle file {out_base_name}_nodes.bin. Attempting to reconstruct from {node_file}...')
        if not os.path.exists(node_file):
            logger.error(f'Missing {node_file} to reconstruct nodes')
            raise FileNotFoundError(f'Missing {node_file} to reconstruct nodes')
        _, node_list, _ = iwfm.iwfm_read_nodes(node_file)
        logger.debug(f'Reconstructed node_list from {node_file}')

    try:
        with open(out_base_name + '_elemnodes.bin', 'rb') as f:
            elem_nodes = pickle.load(f)
        logger.debug(f'Loaded pickle file {out_base_name}_elemnodes.bin')
    except (pickle.UnpicklingError, OSError):
        elem_file = out_base_name + '_Elements.dat'
        logger.warning(f'Failed to load pickle file {out_base_name}_elemnodes.bin. Attempting to reconstruct from {elem_file}...')
        if not os.path.exists(elem_file):
            logger.error(f'Missing {elem_file} to reconstruct element nodes')
            raise FileNotFoundError(f'Missing {elem_file} to reconstruct element nodes')
        _, elem_nodes, _ = iwfm.iwfm_read_elements(elem_file)
        logger.debug(f'Reconstructed elem_nodes from {elem_file}')

    try:
        with open(out_base_name + '_node_coords.bin', 'rb') as f:
            node_coords = pickle.load(f)
        logger.debug(f'Loaded pickle file {out_base_name}_node_coords.bin')
    except (pickle.UnpicklingError, OSError):
        node_file = out_base_name + '_Nodes.dat'
        logger.warning(f'Failed to load pickle file {out_base_name}_node_coords.bin. Attempting to reconstruct from {node_file}...')
        if not os.path.exists(node_file):
            logger.error(f'Missing {node_file} to reconstruct node coordinates')
            raise FileNotFoundError(f'Missing {node_file} to reconstruct node coordinates')
        node_coords, _, _ = iwfm.iwfm_read_nodes(node_file)
        logger.debug(f'Reconstructed node_coords from {node_file}')

    try:
        with open(out_base_name + '_snodes.bin', 'rb') as f:
            snode_dict = pickle.load(f)
        logger.debug(f'Loaded pickle file {out_base_name}_snodes.bin')
    except (pickle.UnpicklingError, OSError):
        stream_file = out_base_name + '_StreamSpec.dat'
        logger.warning(f'Failed to load pickle file {out_base_name}_snodes.bin. Attempting to reconstruct from {stream_file}...')
        if not os.path.exists(stream_file):
            logger.error(f'Missing {stream_file} to reconstruct stream nodes')
            raise FileNotFoundError(f'Missing {stream_file} to reconstruct stream nodes')
        _, _, stnodes_dict, _, _ = iwfm.iwfm_read_streams(stream_file)
        snode_dict = {k: v[0] for k, v in stnodes_dict.items()}
        logger.debug(f'Reconstructed snode_dict from {stream_file}')

    try:
        with open(out_base_name + '_sub_snodes.bin', 'rb') as f:
            sub_snodes = pickle.load(f)
        logger.debug(f'Loaded pickle file {out_base_name}_sub_snodes.bin')
    except (pickle.UnpicklingError, OSError):
        stream_file = out_base_name + '_StreamSpec.dat'
        logger.warning(f'Failed to load pickle file {out_base_name}_sub_snodes.bin. Attempting to reconstruct from {stream_file}...')
        if not os.path.exists(stream_file):
            logger.error(f'Missing {stream_file} to reconstruct submodel stream nodes')
            raise FileNotFoundError(f'Missing {stream_file} to reconstruct submodel stream nodes')
        _, snodes_list, _, _, _ = iwfm.iwfm_read_streams(stream_file)
        sub_snodes = [row[0] for row in snodes_list]
        logger.debug(f'Reconstructed sub_snodes from {stream_file}')

    if verbose:
        print('  Read model elements, nodes, node coordinates and stream nodes')

    if have_lake:
        try:
            with open(out_base_name + '_lakes.bin', 'rb') as f:
                lake_info = pickle.load(f)
            logger.debug(f'Loaded pickle file {out_base_name}_lakes.bin')
        except (pickle.UnpicklingError, OSError):
            lake_file = out_base_name + '_Lakes.dat'
            logger.warning(f'Failed to load pickle file {out_base_name}_lakes.bin. Attempting to reconstruct from {lake_file}...')
            if not os.path.exists(lake_file):
                logger.error(f'Missing {lake_file} to reconstruct lake info')
                raise FileNotFoundError(f'Missing {lake_file} to reconstruct lake info')
            _, lake_info = iwfm.iwfm_read_lake(lake_file)
            logger.debug(f'Reconstructed lake_info from {lake_file}')
        if verbose:
            print('  Read model lakes')

    # -- create bounding polygon
    bounding_poly = gis.elem2boundingpoly(elem_nodes, node_coords)

    # -- create submodel Small Watersheds file
    iwfm.sub_swhed_file(sim_files.swshed_file, sim_files_new.swshed_file, node_list, snode_dict, verbose)

    # -- create submodel Unsaturated Zone file
    iwfm.sub_unsat_file(sim_files.unsat_file, sim_files_new.unsat_file, elem_list, verbose)

    # -- process submodel Groundwater files
    iwfm.sub_gw_file(sim_files, sim_files_new, node_list, elem_list, bounding_poly, sim_base_path, verbose=verbose)

    # -- process submodel Streams file
    iwfm.sub_streams_file(sim_files, sim_files_new, elem_list, sub_snodes, sim_base_path, verbose)

    # -- process submodel Rootzone file
    iwfm.sub_rootzone_file(sim_files, sim_files_new, elem_list, sub_snodes, sim_base_path, verbose)

    # -- process submodel Lake file
    if have_lake:
        logger.debug('TO DO: Lake process files')

    if verbose:
        print(" ")


    # -- write new simulation main input file
    iwfm.sub_sim_file(in_sim_file, sim_files_new, have_lake)
    if verbose:
        print(f'  Wrote submodel simulation file {sim_files_new.sim_name}')

    return  # ================================================================
    return


if __name__ == "__main__":
    ''' Run iwfm_sub_sim() from command line '''
    import sys
    import iwfm.debug as idb
    import iwfm
    from iwfm.debug import parse_cli_flags

    verbose, debug = parse_cli_flags()


    if len(sys.argv) > 1:              # arguments are listed on the command line
        in_sim_file = sys.argv[1]      # old model simulaiton.in file
        elem_pairs_file = sys.argv[2]  # file with element pairs
        out_base_name = sys.argv[3]    # output file base name
    else:  # ask for file names from terminal
        in_sim_file     = input('Existing IWFM Simulation.in file: ')
        elem_pairs_file = input('Element pairs file: ')
        out_base_name   = input('Output file base name: ')

    # == test that the input files exist
    iwfm.file_test(in_sim_file)
    iwfm.file_test(elem_pairs_file)

    idb.exe_time()  # initialize timer
    iwfm_sub_sim(in_sim_file, elem_pairs_file, out_base_name, verbose=verbose)

    if verbose:
        print(' ')
        print(
            f'  Created submodel {out_base_name} simulation files from {in_sim_file}.'
        )  # update cli
    idb.exe_time()  # print elapsed time
