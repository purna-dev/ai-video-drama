import unittest

from scripts.validate_and_export import validate_project


def project(**config):
    return {
        "project_name": "Test", "project_slug": "test", "style_prefix": "",
        "video_config": config, "characters": [{"code": "S1"}],
        "shots": [{
            "id": "A", "episode": 1, "shot_index": 1, "title": "Test",
            "scene_id": "room", "seed": 1, "use_prev_last_frame": False,
            "prompt": "integrated_multimodal_description: [Shot 1]\noverall_soundscape:\nnon_diegetic_music:",
        }],
    }


class ShotTimingTests(unittest.TestCase):
    def test_invalid_config_even_with_shot_override(self):
        for field in ("fps", "video_frames"):
            for value in (0, -1, None, True):
                with self.subTest(field=field, value=value):
                    data = project(**{field: value})
                    data["shots"][0]["video_frames"] = 48
                    errors, _, rows = validate_project(data)
                    self.assertIn(f"video_config.{field}", " ".join(errors))
                    self.assertEqual(rows, [])

    def test_bad_override_identifies_shot_and_skips_its_duration(self):
        for value in (0, -1):
            with self.subTest(value=value):
                data = project()
                data["shots"].append(dict(data["shots"][0], id="B", shot_index=2, video_frames=value))
                errors, _, rows = validate_project(data)
                self.assertIn("[B] video_frames", " ".join(errors))
                self.assertEqual([row["id"] for row in rows], ["A"])

    def test_defaults_and_override(self):
        data = project()
        data["shots"].append(dict(data["shots"][0], id="B", shot_index=2, video_frames=48))
        errors, _, rows = validate_project(data)
        self.assertEqual(errors, [])
        self.assertEqual([row["dur"] for row in rows], [124 / 24, 2.0])

    def test_explicit_config(self):
        errors, _, rows = validate_project(project(fps=24, video_frames=48))
        self.assertEqual(errors, [])
        self.assertEqual(rows[0]["dur"], 2.0)
