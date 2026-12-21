import logging
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pyarrow as pa
import pyarrow.parquet as pq

from scenerio_data_engine.schemas import SAMPLE_SCHEMA

logger = logging.getLogger(__name__)


def read_samples(nusc: Any) -> Iterator[dict[str, Any]]:
    """
    Walks through every scene in nuScenes, follows the chain of samples from first to the
    last, and for each one pulls the front camera image path and the ego-vehicle pose. It
    builds one flat dictionary per sample and is a generator, handling one row at a time.

    Args:
        nusc: nuScenes object
    """
    for scene in nusc.scene:
        token = scene["first_sample_token"]
        while token:
            sample = nusc.get("sample", token)
            cam = nusc.get("sample_data", sample["data"]["CAM_FRONT"])
            pose = nusc.get("ego_pose", cam["ego_pose_token"])
            yield {
                "scene": scene["name"],
                "sample_token": token,
                "timestamp_us": sample["timestamp"],
                "image_path": cam["filename"],
                "ego_x": pose["translation"][0],
                "ego_y": pose["translation"][1],
                "num_annotations": len(sample["anns"]),
            }
            token = sample["next"]


def write_samples(rows: Iterator[dict[str, Any]], out_path: Path) -> int:
    """Write sample rows to a Parquet file

    Collects the rows into an Arrow table using the schema, creates
    the output folder if needed, writes a parquet file, and logs the row count.

    Args:
        rows: Iterator of flat sample dictionaries
        out_path: Destination path for the Parquet file

    Returns:
        The number of rows written
    """
    table = pa.Table.from_pylist(list(rows), schema=SAMPLE_SCHEMA)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(table, out_path)
    num_rows: int = table.num_rows
    logger.info("Wrote %d rows to %s", num_rows, out_path)
    return num_rows
