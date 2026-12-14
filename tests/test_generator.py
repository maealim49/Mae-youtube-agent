import unittest

import generator


class GeneratorTests(unittest.TestCase):
    def test_ideas_are_turkish_and_warn_when_canon_is_missing(self):
        result = generator.generate_ideas({})
        self.assertEqual(len(result["ideas"]), 3)
        self.assertIn("kanonu", result["continuity_note"])
        self.assertTrue(all(idea["title"] and idea["summary"] for idea in result["ideas"]))

    def test_package_has_six_timed_scenes_and_all_platforms(self):
        result = generator.generate_package(
            {"concept": "Kayıp melodinin izi", "characters": "Ada — gezgin", "lore": "Ada eski istasyona daha önce gitmedi."},
            {"AI_PROVIDER": "template"},
        )
        self.assertEqual(result["duration_seconds"], 60)
        self.assertEqual(len(result["scenes"]), 6)
        self.assertEqual(result["scenes"][0]["time"], "00:00–00:10")
        self.assertEqual(result["scenes"][-1]["time"], "00:50–01:00")
        self.assertIn("Ada", result["scenes"][0]["visual_prompt"])
        self.assertEqual(set(result["social"]), {"youtube", "tiktok", "instagram"})
        self.assertTrue(all({"title", "description"} <= set(item) for item in result["social"].values()))
        self.assertEqual(len(result["voiceover"].splitlines()), 6)
        spoken_words = sum(len(scene["voiceover"].split()) for scene in result["scenes"])
        self.assertGreaterEqual(spoken_words, 100)
        self.assertLessEqual(spoken_words, 160)

    def test_missing_api_key_fails_only_when_paid_provider_is_selected(self):
        with self.assertRaisesRegex(RuntimeError, "OPENAI_API_KEY"):
            generator.generate_package({"concept": "Deneme"}, {"AI_PROVIDER": "openai"})
        result = generator.generate_package({"concept": "Deneme"}, {"AI_PROVIDER": "template"})
        self.assertEqual(result["duration_seconds"], 60)

    def test_rejects_oversized_concept(self):
        with self.assertRaisesRegex(ValueError, "en fazla 500"):
            generator.generate_package({"concept": "x" * 501}, {"AI_PROVIDER": "template"})

    def test_kael_template_uses_shadow_lord_story_beats(self):
        result = generator.generate_package(
            {
                "concept": "Karanlık ormanda bir işaret bulur",
                "characters": "Kael — beyaz saçlı, bordo pelerinli kılıç ustası\\nGölge Lordu — ana düşman",
                "lore": "Gölge Lordu ana düşmandır.",
                "constraints": "Kael'in beyaz saçları, bordo pelerini ve kılıcı değişmeyecek.",
                "tone": "Karanlık, epik ve sinematik",
            },
            {"AI_PROVIDER": "template"},
        )
        self.assertIn("Gölge Lordu", result["scenes"][0]["action"])
        self.assertIn("Kael", result["scenes"][2]["action"])
        self.assertIn("mührü", result["scenes"][5]["action"])
        self.assertIn("ücretsiz şablon", result["continuity_note"].lower())


if __name__ == "__main__":
    unittest.main()
