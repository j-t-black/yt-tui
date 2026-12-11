import json
from pathlib import Path

from yt_tui.core import ingest


def _fake_yt_dlp(video_id):
    def run(cmd, capture_output, text):
        out = Path(cmd[cmd.index("-P") + 1])
        (out / f"{video_id}.info.json").write_text(json.dumps({"id": video_id, "title": video_id}))
        (out / f"{video_id}.en.srt").write_text("1\n00:00:00,000 --> 00:00:01,000\nhi\n")

        class P:
            returncode = 0
            stderr = ""
        return P()
    return run


def test_ingest_ignores_files_left_by_earlier_runs(tmp_path, monkeypatch):
    monkeypatch.setattr(ingest, "check_yt_dlp", lambda: True)
    monkeypatch.setattr(ingest.subprocess, "run", _fake_yt_dlp("aaaaaaaaaaa"))
    ingest.ingest("https://youtu.be/aaaaaaaaaaa", tmp_path)

    monkeypatch.setattr(ingest.subprocess, "run", _fake_yt_dlp("bbbbbbbbbbb"))
    meta = ingest.ingest("https://youtu.be/bbbbbbbbbbb", tmp_path)

    assert meta.video_id == "bbbbbbbbbbb"
    assert meta.srt_path.name.startswith("bbbbbbbbbbb")
