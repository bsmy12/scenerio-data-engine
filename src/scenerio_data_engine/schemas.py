import pyarrow as pa

SAMPLE_SCHEMA = pa.schema(
    [
        ("scene", pa.string()),
        ("sample_token", pa.string()),
        ("timestamp_us", pa.int64()),
        ("image_path", pa.string()),
        ("ego_x", pa.float64()),
        ("ego_y", pa.float64()),
        ("num_annotations", pa.int32()),
    ]
)
