"""LeetCode 146. LRU Cache

https://leetcode.com/problems/lru-cache

get and put each run in O(1) time. A hash map gives direct access to each
entry, and a doubly linked list keeps usage order so the least recently
used key can be evicted without a scan. Space is O(capacity).
"""

from __future__ import annotations


class _Node:
    __slots__ = ("key", "value", "prev", "next")

    def __init__(self, key: int = 0, value: int = 0) -> None:
        self.key = key
        self.value = value
        self.prev: _Node | None = None
        self.next: _Node | None = None


class LRUCache:
    def __init__(self, capacity: int) -> None:
        self.capacity = capacity
        self._nodes: dict[int, _Node] = {}
        # Sentinels remove edge cases when inserting and evicting.
        self._head = _Node()  # most recently used side
        self._tail = _Node()  # least recently used side
        self._head.next = self._tail
        self._tail.prev = self._head

    def get(self, key: int) -> int:
        node = self._nodes.get(key)
        if node is None:
            return -1
        self._move_to_front(node)
        return node.value

    def put(self, key: int, value: int) -> None:
        node = self._nodes.get(key)
        if node is not None:
            node.value = value
            self._move_to_front(node)
            return

        if len(self._nodes) >= self.capacity:
            self._evict_least_recent()

        node = _Node(key, value)
        self._nodes[key] = node
        self._add_after_head(node)

    def _move_to_front(self, node: _Node) -> None:
        self._unlink(node)
        self._add_after_head(node)

    def _add_after_head(self, node: _Node) -> None:
        first = self._head.next
        assert first is not None
        node.prev = self._head
        node.next = first
        self._head.next = node
        first.prev = node

    def _unlink(self, node: _Node) -> None:
        prev_node = node.prev
        next_node = node.next
        assert prev_node is not None and next_node is not None
        prev_node.next = next_node
        next_node.prev = prev_node
        node.prev = None
        node.next = None

    def _evict_least_recent(self) -> None:
        lru = self._tail.prev
        assert lru is not None and lru is not self._head
        self._unlink(lru)
        del self._nodes[lru.key]


if __name__ == "__main__":
    cache = LRUCache(2)
    cache.put(1, 1)
    cache.put(2, 2)
    assert cache.get(1) == 1
    cache.put(3, 3)  # evicts key 2
    assert cache.get(2) == -1
    cache.put(4, 4)  # evicts key 1
    assert cache.get(1) == -1
    assert cache.get(3) == 3
    assert cache.get(4) == 4

    # Updating an existing key refreshes recency and must not evict.
    cache = LRUCache(2)
    cache.put(1, 1)
    cache.put(2, 2)
    cache.put(1, 10)
    cache.put(3, 3)  # evicts key 2, keeps the updated key 1
    assert cache.get(2) == -1
    assert cache.get(1) == 10
    assert cache.get(3) == 3

    # Capacity 1 keeps only the latest key.
    cache = LRUCache(1)
    cache.put(1, 1)
    cache.put(2, 2)
    assert cache.get(1) == -1
    assert cache.get(2) == 2
    cache.put(2, 20)
    assert cache.get(2) == 20

    print("all tests passed")
