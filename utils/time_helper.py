import time
from datetime import datetime, timezone


def utc_now_iso() -> str:
    """
    Returns the current UTC timestamp formatted as an ISO-8601 string.

    Args:
        None.

    Returns:
        ISO-8601 formatted UTC timestamp string.
    """
    return datetime.now(timezone.utc).isoformat()


def measure_latency_ms(start_perf: float) -> float:
    """
    Computes elapsed milliseconds from a high-resolution performance counter start time.

    Args:
        start_perf: Start timestamp obtained from time.perf_counter().

    Returns:
        Elapsed duration in milliseconds rounded to 2 decimal places.
    """
    return round((time.perf_counter() - start_perf) * 1000.0, 2)
