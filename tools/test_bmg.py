import struct
import unittest
from bmg import decode_message, encode_message, read_bmg, patch_bmg

class BmgTests(unittest.TestCase):
    def test_roundtrip(self):
        raw = b"\xe9\x1a\x05\x00\x00\x00\n{}\x81\x00"
        text, actual = decode_message(raw, 0)
        self.assertEqual(actual, raw)
        self.assertEqual(text, "é{1a05000000}\n{{}}{byte:81}")
        self.assertEqual(encode_message(text), raw)

    def test_bad_tag(self):
        with self.assertRaises(ValueError):
            decode_message(b"\x1a\x01\x00", 0)

    def test_sections(self):
        def section(name, content):
            return name + struct.pack(">I", len(content) + 8) + content
        inf = section(b"INF1", struct.pack(">HHH", 1, 20, 2) + b"\0\0" + struct.pack(">I", 1) + bytes(16))
        dat = section(b"DAT1", b"\0Salut!\0")
        mid = section(b"MID1", struct.pack(">H", 1) + bytes(6) + struct.pack(">I", 1234))
        header = b"MESGbmg1" + struct.pack(">II", 32 + len(inf+dat+mid), 3) + b"\x01" + bytes(15)
        result = read_bmg(header+inf+dat+mid)
        self.assertEqual(result["group"], 2)
        self.assertEqual(result["messages"][0]["id"], 1234)
        self.assertEqual(result["messages"][0]["text"], "Salut!")

    def test_final_fli_padding(self):
        inf = b"INF1" + struct.pack(">IHHH", 32, 1, 16, 0) + bytes(2) + struct.pack(">I", 1) + bytes(12)
        dat = b"DAT1" + struct.pack(">I", 32) + b"\0Salut!\0" + bytes(16)
        fli = b"FLI1" + struct.pack(">IH", 32, 1) + bytes(6) + bytes(8)
        header = b"MESGbmg1" + struct.pack(">II", 128, 3) + b"\x01" + bytes(15)
        result = read_bmg(header + inf + dat + fli)
        self.assertEqual(result["messages"][0]["text"], "Salut!")
        self.assertEqual(result["sections"][-1]["missing_padding"], 8)
        with self.assertRaises(ValueError):
            read_bmg(header + inf + dat + fli[:-1])

    def test_patch_preserves_original_pool_and_flow(self):
        inf = b"INF1" + struct.pack(">IHHH", 64, 2, 20, 0) + bytes(2) + struct.pack(">I", 1) + bytes(16) + struct.pack(">I", 1) + bytes(16) + bytes(8)
        raw = b"\0Salut!{".replace(b"{", b"\x1a\x05\0\0\0") + b"\0"
        dat = b"DAT1" + struct.pack(">I", 32) + raw + bytes(24 - len(raw))
        fli = b"FLI1" + struct.pack(">IH", 32, 1) + bytes(6) + bytes(8)
        header = b"MESGbmg1" + struct.pack(">II", 160, 3) + b"\x01" + bytes(15)
        original = header + inf + dat + fli
        self.assertEqual(patch_bmg(original, {}), original)
        rebuilt = patch_bmg(original, {0: "Allô, ça va?{1a05000000}"})
        result = read_bmg(rebuilt)
        self.assertEqual(result["messages"][0]["text"], "Allô, ça va?{1a05000000}")
        self.assertEqual(result["messages"][1]["text"], "Salut!{1a05000000}")
        self.assertEqual(rebuilt[104:128], original[104:128])
        self.assertTrue(rebuilt.endswith(fli))
        self.assertEqual(result["sections"][-1]["missing_padding"], 8)
        with self.assertRaises(ValueError):
            patch_bmg(original, {0: "Salut sans code"})

if __name__ == "__main__":
    unittest.main()
