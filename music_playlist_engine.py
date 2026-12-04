"""
Music Playlist Engine
Data Structures and Algorithms - Mini-Project

This program implements three kinds of linked-list playlists:
    1. SinglyPlaylist   - each node has a `next` reference; last node -> None
    2. DoublyPlaylist   - each node has `next` and `prev`; head.prev and
                          tail.next are both None
    3. CircularPlaylist - singly linked, but the last node points back to
                          the head

Each playlist keeps a `current` pointer. "Playing" the next song just means
moving that pointer, no audio is involved.

Time complexity summary (n = number of songs)
---------------------------------------------
Operation        Singly   Doubly   Circular   Array/list
add at end       O(n)     O(1)     O(1)       O(1) amortised
remove by id     O(n)     O(n)     O(n)       O(n)
search by id     O(n)     O(n)     O(n)       O(n)
next song        O(1)     O(1)     O(1)       O(1)
previous song    -        O(1)     -          O(1)
reverse          O(n)     O(n)     O(n)       O(n)
Space: every linked list uses O(n) extra for the node references
(the doubly list stores two references per node, the singly one stores one).
An array has no per-node references, but inserting or deleting in the
middle shifts elements, while a linked list only changes a few references.
"""


# ---------------------------------------------------------------
# Data model
# ---------------------------------------------------------------
class Song:
    """One song record: unique id, title, artist, album, duration (seconds)."""

    def __init__(self, song_id, title, artist, album, duration):
        if not isinstance(duration, int) or duration <= 0:
            raise ValueError("Duration must be a positive integer (seconds).")
        self.id = song_id
        self.title = title
        self.artist = artist
        self.album = album
        self.duration = duration

    def __str__(self):
        return f"{self.id}: {self.title} - {self.artist} ({self.duration}s)"


class Node:
    """A node holds one song. `prev` is only used by the doubly list."""

    def __init__(self, song):
        self.song = song
        self.next = None
        self.prev = None


# ---------------------------------------------------------------
# 4.1 Singly linked playlist
# ---------------------------------------------------------------
class SinglyPlaylist:
    def __init__(self):
        self.head = None
        self.current = None   # the song that is "playing"
        self.size = 0

    def find(self, song_id):
        """Return the node with this id, or None. O(n)."""
        node = self.head
        while node:
            if node.song.id == song_id:
                return node
            node = node.next
        return None

    def add(self, song):
        """Add a song at the end. Duplicate ids are rejected. O(n)."""
        if self.find(song.id):
            print("Rejected: duplicate song id", song.id)
            return False
        new_node = Node(song)
        if self.head is None:
            self.head = self.current = new_node
        else:
            last = self.head
            while last.next:          # walk to the last node
                last = last.next
            last.next = new_node
        self.size += 1
        return True

    def remove(self, song_id):
        """Remove a song by id. Returns True if it was found. O(n)."""
        previous, node = None, self.head
        while node and node.song.id != song_id:
            previous, node = node, node.next
        if node is None:
            return False

        if self.current is node:      # current must never point to a removed node
            self.current = node.next or self.head
        if previous is None:          # removing the head
            self.head = node.next
        else:
            previous.next = node.next
        self.size -= 1
        if self.size == 0:
            self.current = None
        return True

    def next_song(self):
        """Move forward one song. Stops at the end of the playlist. O(1)."""
        if self.current is None:
            return None
        if self.current.next:
            self.current = self.current.next
        else:
            print("End of playlist reached.")
        return self.current.song

    def reverse(self):
        """Reverse the list in place by flipping every `next`. O(n)."""
        previous, node = None, self.head
        while node:
            following = node.next
            node.next = previous
            previous = node
            node = following
        self.head = previous

    def to_list(self):
        songs, node = [], self.head
        while node:
            songs.append(node.song)
            node = node.next
        return songs

    def show(self):
        node = self.head
        while node:
            marker = "  <- now playing" if node is self.current else ""
            print(" ", node.song, marker)
            node = node.next


# ---------------------------------------------------------------
# 4.2 Doubly linked playlist
# ---------------------------------------------------------------
class DoublyPlaylist(SinglyPlaylist):
    """Re-uses find / next_song / show / to_list from the singly version."""

    def __init__(self):
        super().__init__()
        self.tail = None

    def add(self, song):
        """Add at the end using the tail pointer. O(1) after the duplicate check."""
        if self.find(song.id):
            print("Rejected: duplicate song id", song.id)
            return False
        new_node = Node(song)
        if self.head is None:
            self.head = self.tail = self.current = new_node
        else:
            new_node.prev = self.tail
            self.tail.next = new_node
            self.tail = new_node
        self.size += 1
        return True

    def remove(self, song_id):
        """Remove a song and fix both neighbours' references."""
        node = self.find(song_id)
        if node is None:
            return False

        if self.current is node:
            self.current = node.next or node.prev

        if node.prev:
            node.prev.next = node.next
        else:
            self.head = node.next      # node was the head
        if node.next:
            node.next.prev = node.prev
        else:
            self.tail = node.prev      # node was the tail

        self.size -= 1
        if self.size == 0:
            self.current = None
        return True

    def previous_song(self):
        """Move back one song. Stops at the start of the playlist. O(1)."""
        if self.current is None:
            return None
        if self.current.prev:
            self.current = self.current.prev
        else:
            print("Start of playlist reached.")
        return self.current.song

    def reverse(self):
        """Swap next and prev in every node, then swap head and tail. O(n)."""
        node = self.head
        while node:
            node.next, node.prev = node.prev, node.next
            node = node.prev           # this is the old `next`
        self.head, self.tail = self.tail, self.head


# ---------------------------------------------------------------
# Circular singly linked playlist
# ---------------------------------------------------------------
class CircularPlaylist:
    """Only a tail pointer is stored, because tail.next is always the head."""

    def __init__(self):
        self.tail = None
        self.current = None
        self.size = 0

    def find(self, song_id):
        """Search at most `size` nodes so we never loop forever. O(n)."""
        if self.tail is None:
            return None
        node = self.tail.next
        for _ in range(self.size):
            if node.song.id == song_id:
                return node
            node = node.next
        return None

    def add(self, song):
        """Add at the end. O(1) after the duplicate check."""
        if self.find(song.id):
            print("Rejected: duplicate song id", song.id)
            return False
        new_node = Node(song)
        if self.tail is None:
            new_node.next = new_node   # a single node points to itself
            self.tail = self.current = new_node
        else:
            new_node.next = self.tail.next
            self.tail.next = new_node
            self.tail = new_node
        self.size += 1
        return True

    def remove(self, song_id):
        node = self.find(song_id)
        if node is None:
            return False

        if self.size == 1:
            self.tail = self.current = None
        else:
            previous = node
            while previous.next is not node:   # find the node before it
                previous = previous.next
            previous.next = node.next
            if self.current is node:
                self.current = node.next
            if self.tail is node:
                self.tail = previous
        self.size -= 1
        return True

    def next_song(self):
        """Move forward; after the last song it wraps to the first. O(1)."""
        if self.current is None:
            return None
        self.current = self.current.next
        return self.current.song

    def reverse(self):
        """Reverse every `next`, then the old head becomes the tail. O(n)."""
        if self.size < 2:
            return
        old_head = self.tail.next
        previous, node = self.tail, old_head
        for _ in range(self.size):
            following = node.next
            node.next = previous
            previous = node
            node = following
        self.tail = old_head

    def to_list(self):
        songs = []
        if self.tail is None:
            return songs
        node = self.tail.next
        for _ in range(self.size):
            songs.append(node.song)
            node = node.next
        return songs

    def show(self):
        if self.tail is None:
            return
        node = self.tail.next
        for _ in range(self.size):
            marker = "  <- now playing" if node is self.current else ""
            print(" ", node.song, marker)
            node = node.next


# ---------------------------------------------------------------
# Tests
# ---------------------------------------------------------------
def ids(playlist):
    return [song.id for song in playlist.to_list()]


def run_tests():
    def make_songs():
        return [
            Song(1, "Bohemian Rhapsody", "Queen", "A Night at the Opera", 354),
            Song(2, "Billie Jean", "Michael Jackson", "Thriller", 294),
            Song(3, "Hotel California", "Eagles", "Hotel California", 391),
        ]

    # Invalid duration is rejected
    try:
        Song(9, "Bad", "Nobody", "None", 0)
        assert False, "duration 0 should fail"
    except ValueError:
        pass

    # --- Singly ---
    s = SinglyPlaylist()
    for song in make_songs():
        s.add(song)
    assert not s.add(make_songs()[0])            # duplicate id rejected
    assert ids(s) == [1, 2, 3]
    s.next_song(); s.next_song(); s.next_song()  # last call hits the end
    assert s.current.song.id == 3
    s.reverse()
    assert ids(s) == [3, 2, 1]
    s.remove(3)                                  # remove the head (also current)
    assert ids(s) == [2, 1] and s.current.song.id == 2
    assert s.find(1) is not None and s.find(3) is None

    # --- Doubly ---
    d = DoublyPlaylist()
    for song in make_songs():
        d.add(song)
    assert d.head.prev is None and d.tail.next is None
    d.next_song(); d.next_song()
    d.previous_song()
    assert d.current.song.id == 2
    d.reverse()
    assert ids(d) == [3, 2, 1]
    assert d.head.prev is None and d.tail.next is None
    d.remove(2)                                  # remove a middle node
    assert ids(d) == [3, 1]
    assert d.head.next is d.tail and d.tail.prev is d.head
    d.remove(3); d.remove(1)                     # empty the list
    assert d.head is None and d.tail is None and d.current is None

    # --- Circular ---
    c = CircularPlaylist()
    for song in make_songs():
        c.add(song)
    assert c.tail.next.song.id == 1              # last points back to head
    played = [c.next_song().id for _ in range(4)]
    assert played == [2, 3, 1, 2]                # wraps around
    c.reverse()
    assert ids(c) == [3, 2, 1] and c.tail.next.song.id == 3
    c.remove(2)
    assert ids(c) == [3, 1]
    c.remove(3); c.remove(1)
    assert c.tail is None and c.size == 0

    print("All tests passed.")


# ---------------------------------------------------------------
# Demo
# ---------------------------------------------------------------
if __name__ == "__main__":
    run_tests()

    songs = [
        Song(1, "Bohemian Rhapsody", "Queen", "A Night at the Opera", 354),
        Song(2, "Billie Jean", "Michael Jackson", "Thriller", 294),
        Song(3, "Hotel California", "Eagles", "Hotel California", 391),
    ]

    print("\nSingly linked playlist")
    singly = SinglyPlaylist()
    for song in songs:
        singly.add(song)
    singly.next_song()
    singly.show()

    print("\nDoubly linked playlist (after reverse)")
    doubly = DoublyPlaylist()
    for song in songs:
        doubly.add(song)
    doubly.reverse()
    doubly.show()

    print("\nCircular playlist (next x4 wraps around)")
    circular = CircularPlaylist()
    for song in songs:
        circular.add(song)
    for _ in range(4):
        print(" ", circular.next_song())
