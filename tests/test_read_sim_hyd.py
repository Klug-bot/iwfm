import os
from datetime import datetime

import numpy as np
import pytest

import iwfm

def create_gw_hyd_file(filepath, data_rows, num_hydrographs=3):
    """Helper to create an IWFM groundwater hydrograph output file for testing."""
    lines = []

    # Header lines (lines 0-8)
    lines.append("*                                        ***************************************")
    lines.append("*                                        *       GROUNDWATER HYDROGRAPH        *")
    lines.append("*                                        *             (UNIT=FEET)             *")
    lines.append("*                                        ***************************************")

    hyd_ids = ''.join(f'{i+1:12d}' for i in range(num_hydrographs))
    lines.append(f"*          HYDROGRAPH ID{hyd_ids}")

    layers = ''.join(f'{1:12d}' for _ in range(num_hydrographs))
    lines.append(f"*                  LAYER{layers}")

    nodes = ''.join(f'{0:12d}' for _ in range(num_hydrographs))
    lines.append(f"*                   NODE{nodes}")

    elements = ''.join(f'{i+1:12d}' for i in range(num_hydrographs))
    lines.append(f"*                ELEMENT{elements}")

    lines.append("*        TIME")

    # Data lines (starting at line 9)
    for date_str, values in data_rows:
        values_str = ''.join(f'{v:12.4f}' for v in values)
        lines.append(f"{date_str}{values_str}")

    filepath.write_text('\n'.join(lines))


class TestReadSimHyd:
    """Tests for the read_sim_hyd function."""

    def test_basic_single_file(self, tmp_path):
        """Test reading single hydrograph file correctly."""
        hyd_file = tmp_path / "hydrograph.out"
        data_rows = [
            ('09/30/1973_24:00', [100.0, 200.0, 300.0]),
            ('10/31/1973_24:00', [105.0, 205.0, 305.0]),
        ]
        create_gw_hyd_file(hyd_file, data_rows, num_hydrographs=3)

        result = iwfm.read_sim_hyd(str(hyd_file))

        assert isinstance(result, np.ndarray)
        assert result.shape == (2, 4)

        # Test dates
        assert isinstance(result[0, 0], datetime)
        assert result[0, 0].year == 1973
        assert result[0, 0].month == 9
        assert result[0, 0].day == 30

        # Test values
        assert abs(result[0, 1] - 100.0) < 0.01
        assert abs(result[1, 3] - 305.0) < 0.01

    def test_date_parsing_error(self, tmp_path):
        """Test that invalid date formats raise a specific ValueError."""
        hyd_file = tmp_path / "hydrograph.out"
        data_rows = [
            ('invalid_date_24:00', [100.0, 200.0, 300.0]),
        ]
        create_gw_hyd_file(hyd_file, data_rows, num_hydrographs=3)

        with pytest.raises(ValueError) as excinfo:
            iwfm.read_sim_hyd(str(hyd_file))

        assert "Error reading" in str(excinfo.value)
        assert "line 10" in str(excinfo.value) # the first data row is at index 9, line 10

    def test_file_not_found(self, tmp_path):
        """Test that nonexistent file raises FileNotFoundError."""
        nonexistent = tmp_path / "nonexistent.out"

        with pytest.raises(FileNotFoundError):
            iwfm.read_sim_hyd(str(nonexistent))
