import hashlib
import os
import struct
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import main as entry  # noqa: E402


class TestPenguinLighthouse(unittest.TestCase):
    def test_png_signature_and_size(self):
        data = entry.png_bytes(entry.render())
        self.assertTrue(data.startswith(b"\x89PNG\r\n\x1a\n"))
        w, h = struct.unpack(">II", data[16:24])
        self.assertEqual((w, h), (1024, 1024))

    def test_deterministic(self):
        a = entry.png_bytes(entry.render())
        b = entry.png_bytes(entry.render())
        self.assertEqual(hashlib.sha256(a).hexdigest(),
                         hashlib.sha256(b).hexdigest())

    def test_picture_is_not_blank_or_flat(self):
        canvas = entry.render()
        colours = {tuple(canvas.px[i:i + 3])
                   for i in range(0, len(canvas.px), 3 * 997)}
        self.assertGreater(len(colours), 40)

    def test_cli_writes_output_dir_entry(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, MAKEFUN_OUTPUT_DIR=tmp)
            subprocess.run([sys.executable, os.path.join(HERE, "main.py")],
                           check=True, env=env, capture_output=True, text=True)
            out = os.path.join(tmp, "entry.png")
            self.assertTrue(os.path.isfile(out))
            with open(out, "rb") as fh:
                self.assertTrue(fh.read(8).startswith(b"\x89PNG"))


if __name__ == "__main__":
    unittest.main()
