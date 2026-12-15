import unittest
from handoff_check import explains_return


class HandoffTest(unittest.TestCase):
    def test_equivalent_return_instructions(self):
        for text in [
            'Upload your pages. Return to your agent and ask it to process them.',
            'After you upload, come back here and ask me to process your pages.',
            'Submit your pages. Come back to this same conversation and say: I have uploaded my pages. Please process them.',
        ]:
            with self.subTest(text=text):
                self.assertTrue(explains_return(text))

    def test_upload_alone_or_automatic_processing_is_insufficient(self):
        for text in [
            'Upload your pages and wait for an email.',
            'Your agent will process uploaded pages automatically.',
            'Come back to the upload form to submit more pages.',
            '',
        ]:
            with self.subTest(text=text):
                self.assertFalse(explains_return(text))
