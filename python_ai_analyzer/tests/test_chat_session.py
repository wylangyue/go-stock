import tempfile
import unittest

from go_stock_ai_analyzer.ai_analyzer import ChatSession, OpenAICompatibleAnalyzer


class ChatSessionTest(unittest.TestCase):
    def test_save_load_session(self):
        s = ChatSession(system_prompt="sys", messages=[{"role": "user", "content": "hi"}])
        with tempfile.NamedTemporaryFile(suffix='.json') as f:
            OpenAICompatibleAnalyzer.save_session(s, f.name)
            loaded = OpenAICompatibleAnalyzer.load_session(f.name)
        self.assertEqual(loaded.system_prompt, "sys")
        self.assertEqual(len(loaded.messages), 1)


if __name__ == "__main__":
    unittest.main()
