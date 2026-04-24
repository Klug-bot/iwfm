import unittest
from unittest.mock import patch, MagicMock
from iwfm.iwfm_adj_crops import iwfm_adj_crops

class TestIwfmAdjCrops(unittest.TestCase):

    @patch('iwfm.file_test')
    @patch('iwfm.write_lu2file')
    @patch('iwfm.file_delete')
    @patch('iwfm.get_change_col')
    @patch('iwfm.read_lu_change_factors')
    @patch('iwfm.read_lu_file')
    @patch('iwfm.read_lu_change_zones')
    def test_iwfm_adj_crops_conversions(
        self,
        mock_read_lu_change_zones,
        mock_read_lu_file,
        mock_read_lu_change_factors,
        mock_get_change_col,
        mock_file_delete,
        mock_write_lu2file,
        mock_file_test
    ):
        mock_read_lu_change_zones.return_value = [
            [1, 1],
            [2, 2],
            [3, 3] # Ignored by the loop
        ]

        mock_read_lu_file.side_effect = [
            (
                [
                    [
                        [0.0],
                        [50.0, 50.0],
                        [10.0, 10.0]
                    ]
                ],
                ['10/31/2000_24:00'],
                [[0, 1, 2]]
            ),
            (
                [
                    [
                        [0.0],
                        [10.0],
                        [20.0]
                    ]
                ],
                ['10/31/2000_24:00'],
                [[0, 1, 2]]
            ),
            (
                [
                    [
                        [0.0],
                        [5.0],
                        [15.0]
                    ]
                ],
                ['10/31/2000_24:00'],
                [[0, 1, 2]]
            )
        ]

        mock_read_lu_change_factors.side_effect = [
            [
                [0, 1.0],
                [1, 0.1],
                [2, 0.0]
            ],
            [
                [0, 1.0],
                [1, 0.0],
                [2, 0.2]
            ]
        ]

        mock_get_change_col.return_value = 1

        iwfm_adj_crops(
            '2000',
            'in_zone.txt',
            'in_chg_NV.txt',
            'in_chg_UR.txt',
            'in_area_npag.txt',
            'in_area_nvrv.txt',
            'in_area_urban.txt',
            'out_base'
        )

        self.assertEqual(mock_file_delete.call_count, 3)
        self.assertEqual(mock_write_lu2file.call_count, 3)

        args_ag, kwargs_ag = mock_write_lu2file.call_args_list[0]
        out_table_ag = args_ag[0]
        self.assertEqual(out_table_ag[0][1], [45.0, 45.0])
        self.assertEqual(out_table_ag[0][2], [8.0, 8.0])

        args_nv, kwargs_nv = mock_write_lu2file.call_args_list[1]
        out_table_nv = args_nv[0]
        self.assertEqual(out_table_nv[0][1][0], 20.0)
        self.assertEqual(out_table_nv[0][2][0], 20.0)

        args_ur, kwargs_ur = mock_write_lu2file.call_args_list[2]
        out_table_ur = args_ur[0]
        self.assertEqual(out_table_ur[0][1][0], 5.0)
        self.assertEqual(out_table_ur[0][2][0], 19.0)

    @patch('iwfm.file_test')
    @patch('iwfm.write_lu2file')
    @patch('iwfm.file_delete')
    @patch('iwfm.get_change_col')
    @patch('iwfm.read_lu_change_factors')
    @patch('iwfm.read_lu_file')
    @patch('iwfm.read_lu_change_zones')
    def test_iwfm_adj_crops_zero_ag_area(
        self,
        mock_read_lu_change_zones,
        mock_read_lu_file,
        mock_read_lu_change_factors,
        mock_get_change_col,
        mock_file_delete,
        mock_write_lu2file,
        mock_file_test
    ):
        mock_read_lu_change_zones.return_value = [[1, 1], [2, 2]]

        mock_read_lu_file.side_effect = [
            ([[ [0.0], [0.0, 0.0] ]], ['10/31/2000_24:00'], [[0, 1]]),
            ([[ [0.0], [10.0] ]], ['10/31/2000_24:00'], [[0, 1]]),
            ([[ [0.0], [5.0] ]], ['10/31/2000_24:00'], [[0, 1]])
        ]

        mock_read_lu_change_factors.side_effect = [
            [[0, 1.0], [1, 0.5]],
            [[0, 1.0], [1, 0.5]]
        ]

        mock_get_change_col.return_value = 1

        iwfm_adj_crops(
            '2000', 'in_zone.txt', 'in_chg_NV.txt', 'in_chg_UR.txt',
            'in_area_npag.txt', 'in_area_nvrv.txt', 'in_area_urban.txt', 'out_base'
        )

        self.assertEqual(mock_write_lu2file.call_count, 3)

        args_ag, _ = mock_write_lu2file.call_args_list[0]
        args_nv, _ = mock_write_lu2file.call_args_list[1]
        args_ur, _ = mock_write_lu2file.call_args_list[2]

        out_table_ag = args_ag[0]
        out_table_nv = args_nv[0]
        out_table_ur = args_ur[0]

        self.assertEqual(out_table_ag[0][1], [0.0, 0.0])
        self.assertEqual(out_table_nv[0][1][0], 10.0)
        self.assertEqual(out_table_ur[0][1][0], 5.0)

if __name__ == '__main__':
    unittest.main()
