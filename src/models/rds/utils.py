import logging
from contextlib import suppress
from dataclasses import asdict, is_dataclass
from datetime import datetime
from typing import Any, Dict, List, Union
from uuid import UUID

# import rapidjson as json
import json
from pydantic import BaseModel

PY_JSON_TYPES = Union[Dict[str, Any], List, str, int, float, bool, None, object]


def json_loads(s: Union[str, bytes, bytearray]) -> PY_JSON_TYPES:
    return json.loads(s, object_hook=from_serializable)


def json_dumps(obj: PY_JSON_TYPES) -> str:
    return json.dumps(obj, default=to_serializable)


def to_serializable(o: Any) -> Any:
    """Convert an object into an object that the JSON encode can serialize.
    Args:
        o: Object to convert.
    Returns:
        Serializable object.
    Raises:
        TypeError: in case no conversion was possible.
    """
    if isinstance(o, UUID):
        return str(o)
    if isinstance(o, datetime):
        return isoformat(o)
    if is_dataclass(o):
        return asdict(o)
    if hasattr(o, "__json__"):
        return o.__json__()
    if hasattr(o, "to_dict"):
        # api_client models all have a to_dict function
        return o.to_dict()
    if isinstance(o, BaseModel):
        return o.dict()
    raise TypeError(f"Could not serialize object of type {o.__class__.__name__} to JSON")


ISO_FORMAT_STR_LEN = len("2019-05-18T15:17:00+00:00")  # assume 'seconds' precision


def from_serializable(dct: Dict[str, Any]) -> Dict[str, Any]:
    """Convert a serializable object into a more specific, custom, Python data type.
    Args:
        dct: Serializable object.
    Returns:
        Either the serializable object itself or a more specific data type if a conversion was possible.
    """
    for k, v in dct.items():
        # We don't want to try converting each string we come across to a `datetime` object, hence we employ a simple
        # and reasonably specific heuristic that identifies likely ISO formatted string candidates
        if isinstance(v, str) and len(v) == ISO_FORMAT_STR_LEN and v[10] == "T":
            with suppress(ValueError, TypeError):
                timestamp = datetime.fromisoformat(v)
                assert timestamp.tzinfo is not None, "All timestamps should contain timezone information."
                dct[k] = timestamp
    return dct


def isoformat(dt: datetime) -> str:
    """ISO format datetime object with max precision limited to seconds.
    Args:
        dt: datatime object to be formatted
    Returns:
        ISO 8601 formatted string
    """
    # IMPORTANT should the format be ever changed, be sure to update TIMESTAMP_REGEX as well!
    return dt.isoformat(timespec="seconds")

