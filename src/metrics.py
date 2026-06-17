import time


class MetricsTracker:
    def __init__(self) -> None:
        self.start_time: float | None = None
        self.first_token_time: float | None = None
        self.token_count: int = 0

    def start(self) -> None:
        self.start_time = time.perf_counter()

    def record_first_token(self) -> None:
        self.first_token_time = time.perf_counter()

    def record_token(self) -> None:
        self.token_count += 1

    @property
    def ttft(self) -> float:
        if self.first_token_time is None or self.start_time is None:
            return 0.0
        return self.first_token_time - self.start_time

    @property
    def tps(self) -> float:
        if self.first_token_time is None or self.token_count == 0:
            return 0.0
        elapsed = time.perf_counter() - self.first_token_time
        return self.token_count / elapsed if elapsed > 0 else 0.0

    def report(self) -> str:
        return (
            f"TTFT: {self.ttft:.3f}s | "
            f"TPS: {self.tps:.1f} tokens/sec | "
            f"Tokens: {self.token_count}"
        )
