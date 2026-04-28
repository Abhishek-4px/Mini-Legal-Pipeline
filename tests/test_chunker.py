import unittest, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from chunker.chunker import chunk_text


class TestChunker(unittest.TestCase):
    def test_size_limit(self):
        """All chunks must be ≤ 800 tokens."""
        text = "This is a test sentence. " * 500
        chunks = chunk_text(text, "Test", "http://test.com")
        for c in chunks:
            self.assertLessEqual(c['token_estimate'], 800)

    def test_required_keys(self):
        """Chunks must have all required keys from spec."""
        text = "Short text for testing."
        chunks = chunk_text(text, "Test", "http://test.com")
        required = ['chunk_id', 'url', 'title', 'section_path', 'page_no',
                     'char_start', 'char_end', 'token_estimate', 'text']
        for key in required:
            self.assertIn(key, chunks[0])

    def test_chunk_id_format(self):
        """chunk_id should be hash:NNNN format."""
        text = "Some text to chunk."
        chunks = chunk_text(text, "Test", "http://test.com")
        self.assertRegex(chunks[0]['chunk_id'], r'^[a-f0-9]+:\d{4}$')

    def test_section_path_is_list(self):
        """section_path should always be a list."""
        text = "# Heading One\n\nSome content here."
        chunks = chunk_text(text, "Test", "http://test.com")
        self.assertIsInstance(chunks[0]['section_path'], list)

    def test_page_no_default(self):
        """Default page_no should be 1."""
        text = "Short text."
        chunks = chunk_text(text, "Test", "http://test.com")
        self.assertEqual(chunks[0]['page_no'], 1)

    def test_overlap_exists(self):
        """With large text, chunks should have overlapping content."""
        text = "The quick brown fox jumps over the lazy dog. " * 200
        chunks = chunk_text(text, "Test", "http://test.com")
        if len(chunks) >= 2:
            # Last part of chunk 0 should appear in chunk 1
            tail_0 = chunks[0]['text'][-50:]
            self.assertIn(tail_0[:20], chunks[1]['text'])


if __name__ == "__main__":
    unittest.main()