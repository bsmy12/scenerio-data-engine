from pathlib import Path
from typing import Any

import pyarrow.parquet as pq

from scenerio_data_engine.ingest import read_samples, write_samples
from scenerio_data_engine.schemas import SAMPLE_SCHEMA


class FakeNuScenes:
    """Minimal stand-in for the NuScenes API: one scene with two chained samples"""

    def __init__(self) -> None:
        self.scene = [{"name": "scene-0001", "first_sample_token": "s1"}]
        self._tables: dict[str, dict[str, dict[str, Any]]] = {
            "sample": {
                "s1": {
                    "timestamp": 1000,
                    "data": {"CAM_FRONT": "d1"},
                    "anns": ["a1", "a2"],
                    "next": "s2",
                },
                "s2": {
                    "timestamp": 2000,
                    "data": {"CAM_FRONT": "d2"},
                    "anns": [],
                    "next": "",  # nuScenes uses an empty string for "no next sample"
                },
            },
            "sample_data": {
                "d1": {"filename": "samples/CAM_FRONT/1.jpg", "ego_pose_token": "p1"},
                "d2": {"filename": "samples/CAM_FRONT/2.jpg", "ego_pose_token": "p2"},
            },
            "ego_pose": {
                "p1": {"translation": [1.0, 2.0, 0.0]},
                "p2": {"translation": [3.0, 4.0, 0.0]},
            },
        }

    def get(self, table: str, token: str) -> dict[str, Any]:
        return self._tables[table][token]


def test_walking_sample_chain() -> None:
    """Confirms that walking from one sample to the next is correct,
    rows are returned in order, and fields are mapped correctly"""
    rows = list(read_samples(FakeNuScenes()))

    assert len(rows) == 2
    assert [r["sample_token"] for r in rows] == ["s1", "s2"]
    assert rows[0] == {
        "scene": "scene-0001",
        "sample_token": "s1",
        "timestamp_us": 1000,
        "image_path": "samples/CAM_FRONT/1.jpg",
        "ego_x": 1.0,
        "ego_y": 2.0,
        "num_annotations": 2,
    }
    assert rows[1]["num_annotations"] == 0


def test_no_scenes() -> None:
    """Covers the empty case when there are no scenes present"""
    nusc = FakeNuScenes()
    nusc.scene = []

    assert list(read_samples(nusc)) == []


def test_ingest_end_to_end(tmp_path: Path) -> None:
    """Ensures that the written file has the right schema and values.
    Wrong types or missed key are caught here."""
    out = tmp_path / "sample.parquet"

    assert write_samples(read_samples(FakeNuScenes()), out) == 2

    table = pq.read_table(out)
    assert table.schema.equals(SAMPLE_SCHEMA)
    assert table.num_rows == 2
    first = table.to_pylist()[0]
    assert first["scene"] == "scene-0001"
    assert first["image_path"] == "samples/CAM_FRONT/1.jpg"
    assert first["num_annotations"] == 2
