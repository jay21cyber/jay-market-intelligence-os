"""File-based cache for raw source outputs with timestamps."""
import json
import os
from datetime import datetime
from pathlib import Path


class SourceCache:
    def __init__(self, cache_dir="outputs/cache"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _get_cache_path(self, source_name, date_str=None):
        """Return path for cached source data."""
        if date_str is None:
            date_str = datetime.now().strftime("%Y-%m-%d")

        safe_source_name = source_name.lower().replace(" ", "_").replace("/", "_")
        filename = f"{date_str}_{safe_source_name}.json"
        return self.cache_dir / filename

    def save(self, source_name, data, source_url=None, status="success"):
        """Cache raw source output with metadata."""
        cache_path = self._get_cache_path(source_name)

        cache_entry = {
            "source_name": source_name,
            "source_url": source_url,
            "fetched_at": datetime.now().isoformat(),
            "status": status,
            "data": data,
        }

        with open(cache_path, "w") as f:
            json.dump(cache_entry, f, indent=2, default=str)

        return cache_path

    def load(self, source_name, date_str=None):
        """Load cached source data."""
        cache_path = self._get_cache_path(source_name, date_str)

        if not cache_path.exists():
            return None

        with open(cache_path, "r") as f:
            return json.load(f)

    def list_today_cache(self):
        """List all cached sources from today."""
        today = datetime.now().strftime("%Y-%m-%d")
        return list(self.cache_dir.glob(f"{today}_*.json"))


class FetchLog:
    """Track fetch success/failure for debugging."""

    def __init__(self, log_dir="outputs/logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.log_file = self.log_dir / f"{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}_fetch.log"

    def log(self, source_name, status, message="", error=None):
        """Log fetch attempt with status."""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "source": source_name,
            "status": status,  # "success", "failure", "partial"
            "message": message,
            "error": str(error) if error else None,
        }

        with open(self.log_file, "a") as f:
            f.write(json.dumps(entry) + "\n")

    def get_summary(self):
        """Return summary of today's fetch attempts."""
        if not self.log_file.exists():
            return {}

        summary = {"success": [], "failure": [], "partial": []}
        with open(self.log_file, "r") as f:
            for line in f:
                entry = json.loads(line)
                status = entry["status"]
                source = entry["source"]
                if status in summary:
                    summary[status].append(source)

        return summary
