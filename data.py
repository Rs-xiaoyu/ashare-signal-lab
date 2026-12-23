"""CSV daily-bar loading and validation (standard library only)."""
from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import date
from pathlib import Path


@dataclass(frozen=True)
class Bar:
    day: date
    open: float
    high: float
    low: float
    close: float
    volume: float

    def validate(self) -> None:
        if min(self.open, self.high, self.low, self.close) <= 0:
            raise ValueError(f"{self.day}: prices must be positive")
        if self.high < max(self.open, self.close, self.low):
            raise ValueError(f"{self.day}: high is below open/close/low")
        if self.low > min(self.open, self.close, self.high):
            raise ValueError(f"{self.day}: low is above open/close/high")
        if self.volume < 0:
            raise ValueError(f"{self.day}: volume must not be negative")


ALIASES = {
    "date": ("date", "day", "日期", "时间"),
    "open": ("open", "开盘", "开盘价"),
    "high": ("high", "最高", "最高价"),
    "low": ("low", "最低", "最低价"),
    "close": ("close", "收盘", "收盘价"),
    "volume": ("volume", "vol", "成交量", "量"),
}


def _pick(row: dict, field: str) -> str:
    for name in ALIASES[field]:
        if name in row and row[name] not in (None, ""):
            return str(row[name]).strip()
    raise ValueError(f"missing column for {field!r}; accepted: {ALIASES[field]}")


def load_csv(path: str | Path) -> list[Bar]:
    """Load daily bars from CSV. Columns: date,open,high,low,close,volume
    (Chinese headers 日期/开盘/最高/最低/收盘/成交量 also accepted)."""
    bars: list[Bar] = []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames is None:
            raise ValueError("empty CSV: no header row")
        for lineno, row in enumerate(reader, start=2):
            try:
                bar = Bar(
                    day=date.fromisoformat(_pick(row, "date")[:10]),
                    open=float(_pick(row, "open")),
                    high=float(_pick(row, "high")),
                    low=float(_pick(row, "low")),
                    close=float(_pick(row, "close")),
                    volume=float(_pick(row, "volume")),
                )
                bar.validate()
            except (ValueError, TypeError) as exc:
                raise ValueError(f"line {lineno}: {exc}") from exc
            bars.append(bar)
    if not bars:
        raise ValueError("no data rows in CSV")
    bars.sort(key=lambda b: b.day)
    for prev, cur in zip(bars, bars[1:]):
        if prev.day == cur.day:
            raise ValueError(f"duplicate date {cur.day}")
    return bars


def write_csv(bars: list[Bar], path: str | Path) -> None:
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["date", "open", "high", "low", "close", "volume"])
        for b in bars:
            writer.writerow([b.day.isoformat(), f"{b.open:.4f}", f"{b.high:.4f}",
                             f"{b.low:.4f}", f"{b.close:.4f}", f"{b.volume:.0f}"])
