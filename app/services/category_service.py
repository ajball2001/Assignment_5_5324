class CategoryService:
    def __init__(self, store=None):
        if store is None:
            from app.store import store as _store
            self._store = _store
        else:
            self._store = store

    def create_category(self, name):
        from app.models import Category
        category = Category(self._store.next_category_id(), name)
        self._store.add_category(category)
        return category

    def get_all_categories(self):
        return self._store.get_all_categories()
