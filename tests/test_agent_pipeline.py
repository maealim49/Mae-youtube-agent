import unittest

import agent_pipeline


class AgentPipelineTests(unittest.TestCase):
    def test_pipeline_returns_agent_report_and_explicit_capabilities(self):
        result = agent_pipeline.run_episode_workflow(
            {
                "concept": "Gölgelerin Uyanışı devam ediyor",
                "characters": "Kael — beyaz saçlı kılıç ustası, bordo pelerin",
                "lore": "Kael'in görünümü korunur. Gölge Lordu ana düşmandır.",
                "constraints": "Karakter tasarımları değişmeyecek.",
                "tone": "Gizemli ve epik",
            },
            {"AI_PROVIDER": "template"},
        )
        self.assertEqual(len(result["scenes"]), 6)
        self.assertEqual(len(result["automation"]["agents"]), 7)
        self.assertFalse(result["automation"]["capabilities"]["video_rendering"])
        self.assertFalse(result["automation"]["capabilities"]["auto_publishing"])

    def test_empty_canon_is_reported_as_quality_warning(self):
        result = agent_pipeline.run_episode_workflow(
            {"concept": "Bir gizem"}, {"AI_PROVIDER": "template"}
        )
        self.assertTrue(any("incili boş" in warning for warning in result["automation"]["quality"]["warnings"]))


if __name__ == "__main__":
    unittest.main()
