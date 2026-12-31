import pytest

from zipreport.fileutils.pathcache import PathCache


class TestPathCache:
    items = [
        "item0.txt",
        "a/b/c/d/item1.txt",
        "a/b/item2.txt",
        "a/b/c/item3.txt",
        "a/b/c/d/item4.txt",
    ]
    total_dirs = 4
    total_files = 5

    def test_path_cache(self):
        cache = PathCache()
        for i in self.items:
            cache.add(i)

        assert cache.path_exists("d") is False
        assert cache.path_exists("item0.txt") is False
        assert cache.path_exists("a") is True
        assert cache.path_exists("a/b/c") is True
        assert cache.path_exists("a/b/c/d") is True

    def test_path_cache_list(self):
        cache = PathCache()
        for i in self.items:
            cache.add(i)

        all_items = cache.list("")
        assert len(all_items) == self.total_dirs + self.total_files

        # test list_files()
        items = cache.list_files("")
        assert len(items) == 1
        assert items[0] == "item0.txt"

        items = cache.list_files("a")
        assert len(items) == 0

        items = cache.list_files("a/b/c/d")
        assert len(items) == 2
        for i in items:
            assert i in ["item4.txt", "item1.txt"]

        # test list_dirs()
        items = cache.list_dirs("a")
        assert len(items) == 1
        assert items[0] == "b/"

    def build(self, items):
        cache = PathCache()
        try:
            for i in items:
                cache.add(i)
        except TypeError as e:
            pytest.fail("PathCache.add() crashed on {}: {}".format(items, e))
        return cache

    def test_issue_44_nested_dir_entry_before_parent(self):
        cache = self.build(["assets/images/", "assets/", "assets/images/foo.png"])
        assert cache.list("") == ["assets/", "assets/images/", "assets/images/foo.png"]

    def test_issue_44_dir_entry_after_contents(self):
        cache = self.build(["assets/images/foo.png", "assets/"])
        assert cache.list("") == ["assets/", "assets/images/", "assets/images/foo.png"]
        assert cache.path_exists("assets/images") is True
        assert cache.list_files("assets/images") == ["foo.png"]

    def test_issue_44_empty_dir_entry_is_a_dir(self):
        cache = self.build(["empty/", "a/b/", "item.txt"])
        assert cache.path_exists("empty") is True
        assert cache.path_exists("a/b") is True
        assert cache.list_files("") == ["item.txt"]
        assert cache.list_dirs("") == ["empty/", "a/"]

    def test_issue_44_guard_files_stay_files(self):
        cache = self.build(["assets.txt", "assets/foo.png", "assets/foo"])
        assert cache.file_exists("assets.txt") is True
        assert cache.file_exists("assets/foo") is True
        assert cache.list_files("assets") == ["foo.png", "foo"]
        assert cache.list_dirs("") == ["assets/"]
