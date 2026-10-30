"""where render.py delivers the phone copy: the project folder for a project intake.py made (its takes sit in raw/,
out of sight), else next to the source clip, as before. One video by default; REEL_MACHINE_DELIVER=both adds the
full-size render"""
import contextlib, io, os, shutil, sys, tempfile, types, unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "pipeline"))
import render  # noqa: E402


class Deliver(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="reel-machine-deliver-")
        self.final = os.path.join(self.tmp, "renders", "lab-v1.mp4")
        os.makedirs(os.path.dirname(self.final))
        with open(self.final, "w") as f:
            f.write("full")
        with open(self.final.replace(".mp4", "-phone.mp4"), "w") as f:
            f.write("phone")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def deliver(self, src, mode=None):
        os.makedirs(os.path.dirname(src), exist_ok=True)
        open(src, "w").close()
        env = {k: v for k, v in os.environ.items() if k not in ("REEL_MACHINE_DELIVER", "REEL_KIT_DELIVER")}
        if mode:
            env["REEL_MACHINE_DELIVER"] = mode
        with mock.patch.dict(os.environ, env, clear=True), contextlib.redirect_stdout(io.StringIO()):
            render.deliver(types.SimpleNamespace(SRC=src, TITLE="My: Video"), "lab-v1", self.final)

    def videos(self, folder):
        return sorted(f for f in os.listdir(folder) if f.endswith(".mp4"))

    def test_an_intake_project_gets_the_phone_copy_in_the_project_folder(self):
        proj = os.path.join(self.tmp, "projects", "lab")
        os.makedirs(os.path.join(proj, "raw"))
        open(os.path.join(proj, "intake.json"), "w").close()
        self.deliver(os.path.join(proj, "raw", "joined.mov"))
        self.assertEqual(self.videos(proj), ["My Video v1.mp4"])
        with open(os.path.join(proj, "My Video v1.mp4")) as f:
            self.assertEqual(f.read(), "phone")
        self.assertFalse([f for f in os.listdir(os.path.join(proj, "raw")) if f.startswith("My Video")])

    def test_a_clip_anywhere_else_gets_it_beside_it(self):
        clips = os.path.join(self.tmp, "Desktop", "raw")             # a folder named raw, but no intake.json above it
        self.deliver(os.path.join(clips, "take.mov"))
        self.assertEqual([f for f in self.videos(clips) if f.startswith("My Video")], ["My Video v1.mp4"])

    def test_deliver_both_adds_the_full_size_render(self):
        clips = os.path.join(self.tmp, "Desktop", "raw")
        self.deliver(os.path.join(clips, "take.mov"), mode="both")
        self.assertEqual([f for f in self.videos(clips) if f.startswith("My Video")],
                         ["My Video v1 (phone).mp4", "My Video v1.mp4"])
        with open(os.path.join(clips, "My Video v1.mp4")) as f:
            self.assertEqual(f.read(), "full")


if __name__ == "__main__":
    unittest.main()
