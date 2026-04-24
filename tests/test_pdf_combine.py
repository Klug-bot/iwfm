import pytest
import os
from unittest.mock import patch, mock_open

# Check if fpdf is available
fpdf = pytest.importorskip("fpdf", reason="fpdf library not installed")

import iwfm

class TestPdfCombine:
    """Tests for the pdf_combine function."""

    @pytest.fixture
    def pypdf2_available(self):
        """Check if PyPDF2 is available."""
        try:
            import PyPDF2  # noqa: F401
            assert PyPDF2 is not None
            return True
        except ImportError:
            pytest.skip("PyPDF2 library not installed")

    def create_test_pdf(self, filepath, content="Test"):
        """Helper to create a simple test PDF."""
        pdf = iwfm.pdf_create()
        pdf.add_page()
        pdf.set_font('Arial', '', 12)
        pdf.cell(0, 10, content)
        pdf.output(str(filepath))

    def test_combine_single_pdf(self, tmp_path, pypdf2_available):
        """Test combining a single PDF."""
        # Create source directory with one PDF
        source_dir = tmp_path / "source"
        source_dir.mkdir()
        self.create_test_pdf(source_dir / "doc1.pdf", "Document 1")

        # Combine
        output_dir = tmp_path / "output"
        output_dir.mkdir()
        count = iwfm.pdf_combine(str(output_dir), str(source_dir), "combined.pdf")

        assert count == 1
        assert (output_dir / "combined.pdf").exists()

    def test_combine_multiple_pdfs(self, tmp_path, pypdf2_available):
        """Test combining multiple PDFs."""
        # Create source directory with multiple PDFs
        source_dir = tmp_path / "source"
        source_dir.mkdir()
        for i in range(3):
            self.create_test_pdf(source_dir / f"doc{i}.pdf", f"Document {i}")

        # Combine
        output_dir = tmp_path / "output"
        output_dir.mkdir()
        count = iwfm.pdf_combine(str(output_dir), str(source_dir), "combined.pdf")

        assert count == 3
        assert (output_dir / "combined.pdf").exists()

    def test_combine_returns_correct_count(self, tmp_path, pypdf2_available):
        """Test that combine returns correct file count."""
        source_dir = tmp_path / "source"
        source_dir.mkdir()
        for i in range(5):
            self.create_test_pdf(source_dir / f"doc{i}.pdf", f"Document {i}")

        output_dir = tmp_path / "output"
        output_dir.mkdir()
        count = iwfm.pdf_combine(str(output_dir), str(source_dir), "combined.pdf")

        assert count == 5

    def test_combine_empty_directory(self, tmp_path, pypdf2_available):
        """Test combining from empty directory."""
        source_dir = tmp_path / "source"
        source_dir.mkdir()

        output_dir = tmp_path / "output"
        output_dir.mkdir()
        count = iwfm.pdf_combine(str(output_dir), str(source_dir), "combined.pdf")

        assert count == 0

    def test_combine_ignores_non_pdf_files(self, tmp_path, pypdf2_available):
        """Test that combine ignores non-PDF files."""
        source_dir = tmp_path / "source"
        source_dir.mkdir()

        # Create PDF and non-PDF files
        self.create_test_pdf(source_dir / "doc1.pdf", "Document 1")
        (source_dir / "readme.txt").write_text("Not a PDF")
        (source_dir / "data.csv").write_text("a,b,c")

        output_dir = tmp_path / "output"
        output_dir.mkdir()
        count = iwfm.pdf_combine(str(output_dir), str(source_dir), "combined.pdf")

        assert count == 1

    def test_combine_creates_valid_pdf(self, tmp_path, pypdf2_available):
        """Test that combined PDF is valid and readable."""
        import PyPDF2

        source_dir = tmp_path / "source"
        source_dir.mkdir()
        for i in range(2):
            self.create_test_pdf(source_dir / f"doc{i}.pdf", f"Document {i}")

        output_dir = tmp_path / "output"
        output_dir.mkdir()
        count = iwfm.pdf_combine(str(output_dir), str(source_dir), "combined.pdf")

        # Verify combined PDF is readable
        combined_path = output_dir / "combined.pdf"
        with open(combined_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            # Combined PDF should have pages and be readable
            assert len(reader.pages) > 0
            # Should have at least as many pages as files combined
            assert len(reader.pages) >= count

    @patch('builtins.open')
    def test_combine_file_not_found(self, mock_file_open, tmp_path, pypdf2_available):
        """Test FileNotFoundError is caught and re-raised."""
        source_dir = tmp_path / "source"
        source_dir.mkdir()
        self.create_test_pdf(source_dir / "doc1.pdf", "Document 1")

        output_dir = tmp_path / "output"
        output_dir.mkdir()

        mock_file_open.side_effect = FileNotFoundError("File not found")

        with pytest.raises(FileNotFoundError):
            iwfm.pdf_combine(str(output_dir), str(source_dir), "combined.pdf")

    @patch('builtins.open')
    def test_combine_permission_error_read(self, mock_file_open, tmp_path, pypdf2_available):
        """Test PermissionError on read is caught and re-raised."""
        source_dir = tmp_path / "source"
        source_dir.mkdir()
        self.create_test_pdf(source_dir / "doc1.pdf", "Document 1")

        output_dir = tmp_path / "output"
        output_dir.mkdir()

        mock_file_open.side_effect = PermissionError("Permission denied")

        with pytest.raises(PermissionError):
            iwfm.pdf_combine(str(output_dir), str(source_dir), "combined.pdf")

    @patch('builtins.open')
    def test_combine_os_error_read(self, mock_file_open, tmp_path, pypdf2_available):
        """Test OSError on read is caught and re-raised."""
        source_dir = tmp_path / "source"
        source_dir.mkdir()
        self.create_test_pdf(source_dir / "doc1.pdf", "Document 1")

        output_dir = tmp_path / "output"
        output_dir.mkdir()

        mock_file_open.side_effect = OSError("OS error")

        with pytest.raises(OSError):
            iwfm.pdf_combine(str(output_dir), str(source_dir), "combined.pdf")

    @patch('builtins.open')
    def test_combine_permission_error_write(self, mock_file_open, tmp_path, pypdf2_available):
        """Test PermissionError on write is caught and re-raised."""
        import io
        source_dir = tmp_path / "source"
        source_dir.mkdir()
        self.create_test_pdf(source_dir / "doc1.pdf", "Document 1")

        output_dir = tmp_path / "output"
        output_dir.mkdir()

        # We need builtins.open to work normally for read, but fail on write.
        # pdf_combine calls open twice: once for read ('rb'), once for write ('wb').
        def side_effect(filepath, mode='r', *args, **kwargs):
            if mode == 'wb':
                raise PermissionError("Permission denied writing")
            return io.open(filepath, mode, *args, **kwargs)

        mock_file_open.side_effect = side_effect

        with pytest.raises(PermissionError):
            iwfm.pdf_combine(str(output_dir), str(source_dir), "combined.pdf")

    @patch('builtins.open')
    def test_combine_os_error_write(self, mock_file_open, tmp_path, pypdf2_available):
        """Test OSError on write is caught and re-raised."""
        import io
        source_dir = tmp_path / "source"
        source_dir.mkdir()
        self.create_test_pdf(source_dir / "doc1.pdf", "Document 1")

        output_dir = tmp_path / "output"
        output_dir.mkdir()

        def side_effect(filepath, mode='r', *args, **kwargs):
            if mode == 'wb':
                raise OSError("OS error writing")
            return io.open(filepath, mode, *args, **kwargs)

        mock_file_open.side_effect = side_effect

        with pytest.raises(OSError):
            iwfm.pdf_combine(str(output_dir), str(source_dir), "combined.pdf")
