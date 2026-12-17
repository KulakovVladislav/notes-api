from copy import deepcopy


class DuplicateNoteError(Exception):
    pass


class NoteNotFoundError(Exception):
    pass


class Note:
    def __init__(self, note_id, title, text, tags=None):
        self.note_id = note_id
        self.title = title
        self.text = text
        self.tags = list(tags) if tags is not None else []

    def __repr__(self) -> str:
        return f"Note({self.note_id!r}, {self.title!r}, {self.text!r}, {self.tags!r})"


class NoteStorage:
    def __init__(self):
        self.dict = {}
        self.count = 0

    def make_note(self, title, text, tags=None):
        for note in self.dict.values():
            if note.text == text:
                raise DuplicateNoteError("note with the same text already exists")
        self.count += 1
        new_note = Note(self.count, title, text, tags)
        self.dict[self.count] = new_note
        return deepcopy(new_note)

    def get_note(self, note_id):
        if note_id not in self.dict:
            raise NoteNotFoundError("note with this id doesn't exist")
        return deepcopy(self.dict[note_id])

    def update_text(self, note_id, new_text):
        if note_id not in self.dict:
            raise NoteNotFoundError("note with this id doesn't exist")
        for note in self.dict.values():
            if note.text == new_text and note.note_id != note_id:
                raise DuplicateNoteError("note with the same text already exists")
        self.dict[note_id].text = new_text
        return self.dict[note_id]

    def delete_note(self, note_id):
        if note_id not in self.dict:
            raise NoteNotFoundError("note with this id doesn't exist")
        del self.dict[note_id]
        return None


storage = NoteStorage()
tags = ["work"]
first_note = storage.make_note("Plan", "# Plan", tags)
second_note = storage.make_note("Ideas", "# Ideas", ["home"])
print(first_note, second_note)
print(storage.get_note(1))
try:
    storage.get_note(99)
except NoteNotFoundError as err:
    print(err)
try:
    storage.make_note("Copy", "# Plan")
except DuplicateNoteError as err:
    print(err)
try:
    storage.get_note(3)
except NoteNotFoundError as err:
    print(err)
tags.append("urgent")
note = storage.get_note(1)
note.text = "# Ideas"
note.tags.append("hacked")
print(storage.get_note(1))
