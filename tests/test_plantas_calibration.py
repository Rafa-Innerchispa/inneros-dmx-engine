"""Verify on-wire RGB calibration without sending packets to real hardware."""
import unittest
from unittest.mock import patch

from src.artnet_controller import ArtNetNode
from src.effects_engine import DynamicEffectsRunner
from src.fixture_profiles import FIXTURE_DICT, FIXTURES


class TestPlantasCalibration(unittest.TestCase):
    def setUp(self):
        self.no_network = patch.object(ArtNetNode, "send")
        self.send = self.no_network.start()
        self.runner = DynamicEffectsRunner(target_ip="127.0.0.1")
        self.node = self.runner.engine.node
        self.node.buffer[:] = bytes([17]) * 512

    def tearDown(self):
        self.runner.stop_current_effect()
        self.node.close()
        self.no_network.stop()

    def test_named_colors_match_owner_verified_channels_and_preserve_every_other_channel(self):
        expected = {
            "rojo": [64, 0, 0], "verde": [0, 64, 0], "azul": [0, 0, 64],
            "amarillo": [64, 64, 0], "cian": [0, 64, 64],
            "blanco": [64, 64, 64], "#804020": [32, 16, 8],
        }
        for color, rgb in expected.items():
            with self.subTest(color=color):
                before = bytes(self.node.buffer)
                self.runner.apply_static_scene(color_name=color, brightness=64, target="tacho_plantas")
                frame = self.node.build_packet()[18:]
                self.assertEqual(list(frame[47:50]), rgb)
                self.assertEqual(frame[:47], before[:47])
                self.assertEqual(frame[50:], before[50:])
        self.assertEqual(self.send.call_count, len(expected))

    def test_virtual_dimmer_supports_zero_and_full_intensity(self):
        for level in (0, 1, 64, 255):
            with self.subTest(level=level):
                self.runner.apply_static_scene(color_name="verde", brightness=level, target="tacho_plantas")
                self.assertEqual(list(self.node.buffer[47:50]), [0, level, 0])

    def test_hardware_dimmer_and_rgbw_profiles_keep_their_existing_channel_values(self):
        self.runner.apply_static_scene(color_name="verde", brightness=64, target="tacho_peces")
        self.assertEqual(list(self.node.buffer[32:36]), [64, 0, 255, 0])
        self.runner.apply_static_scene(color_name="blanco", brightness=64, target="tacho_central")
        self.assertEqual(list(self.node.buffer[39:44]), [64, 0, 0, 0, 255])

    def test_calibrated_footprint_does_not_overlap_other_fixtures(self):
        plantas = FIXTURE_DICT["tacho_plantas"]
        self.assertEqual((plantas.base_channel, plantas.num_channels), (48, 3))
        self.assertEqual(plantas.channels, {"red": 48, "green": 49, "blue": 50})
        for other in FIXTURES:
            if other.id != plantas.id:
                self.assertTrue(set(plantas.channels.values()).isdisjoint(other.channels.values()))


if __name__ == "__main__":
    unittest.main()
