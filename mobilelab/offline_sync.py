"""Day 6: Offline-First Sync & LWW-CRDT Conflict Resolution Audits."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Sequence


@dataclass(frozen=True)
class SyncMutation:
    op_id: str
    entity_id: str
    field_name: str
    value: Any
    hlc_ts: int
    device_id: str


@dataclass
class OfflineSyncEngine:
    """Deterministic LWW-Register CRDT replica with idempotent offline outbox."""

    device_id: str
    _registers: dict[tuple[str, str], tuple[int, str, Any]] = field(default_factory=dict)
    _applied_ops: set[str] = field(default_factory=set)
    outbox: list[SyncMutation] = field(default_factory=list)

    def enqueue_local(self, mutation: SyncMutation) -> None:
        self.apply_mutation(mutation)
        self.outbox.append(mutation)

    def apply_mutation(self, mutation: SyncMutation) -> bool:
        """Apply a mutation idempotently using (hlc_ts, device_id) LWW ordering."""
        if mutation.op_id in self._applied_ops:
            return False

        key = (mutation.entity_id, mutation.field_name)
        incoming_rank = (mutation.hlc_ts, mutation.device_id)
        current = self._registers.get(key)

        self._applied_ops.add(mutation.op_id)
        if current is None or incoming_rank > (current[0], current[1]):
            self._registers[key] = (mutation.hlc_ts, mutation.device_id, mutation.value)
            return True
        return False

    def flush_outbox(self) -> list[SyncMutation]:
        batch = list(self.outbox)
        self.outbox.clear()
        return batch

    def snapshot(self) -> dict[str, dict[str, Any]]:
        result: dict[str, dict[str, Any]] = {}
        for (entity_id, field_name), (_, _, val) in sorted(self._registers.items()):
            result.setdefault(entity_id, {})[field_name] = val
        return result


def verify_crdt_convergence(
    device_a_ops: Sequence[SyncMutation],
    device_b_ops: Sequence[SyncMutation],
) -> dict[str, object]:
    """Simulate bidirectional airplane-mode sync with duplicate & out-of-order delivery."""
    replica_a = OfflineSyncEngine(device_id="ios-device-a")
    replica_b = OfflineSyncEngine(device_id="android-device-b")

    for op in device_a_ops:
        replica_a.enqueue_local(op)
    for op in device_b_ops:
        replica_b.enqueue_local(op)

    # Flush in opposite orders + duplicate replay to prove commutativity & idempotency
    batch_a = replica_a.flush_outbox()
    batch_b = replica_b.flush_outbox()

    for op in reversed(batch_b):
        replica_a.apply_mutation(op)
    for op in batch_b:  # duplicate replay
        replica_a.apply_mutation(op)

    for op in batch_a:
        replica_b.apply_mutation(op)
    for op in reversed(batch_a):  # duplicate replay
        replica_b.apply_mutation(op)

    snap_a = replica_a.snapshot()
    snap_b = replica_b.snapshot()
    converged = snap_a == snap_b

    return {
        "converged": converged,
        "replica_a": snap_a,
        "replica_b": snap_b,
        "total_ops_applied_a": len(replica_a._applied_ops),
        "total_ops_applied_b": len(replica_b._applied_ops),
    }
