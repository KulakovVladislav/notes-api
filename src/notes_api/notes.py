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
        self.notes = {}
        self.last_id = 0

    def make_note(self, title, text, tags=None):
        for note in self.notes.values():
            if note.text == text:
                raise DuplicateNoteError("note with the same text already exists")
        self.last_id += 1
        new_note = Note(self.last_id, title, text, tags)
        self.notes[self.last_id] = new_note
        return deepcopy(new_note)

    def get_note(self, note_id):
        if note_id not in self.notes:
            raise NoteNotFoundError(f"note with id {note_id} doesn't exist")
        return deepcopy(self.notes[note_id])

    def update_text(self, note_id, new_text):
        if note_id not in self.notes:
            raise NoteNotFoundError("note with this id doesn't exist")
        for note in self.notes.values():
            if note.text == new_text and note.note_id != note_id:
                raise DuplicateNoteError("note with the same text already exists")
        self.notes[note_id].text = new_text
        return deepcopy(self.notes[note_id])

    def delete_note(self, note_id):
        if note_id not in self.notes:
            raise NoteNotFoundError(f"note with id {note_id} doesn't exist")
        del self.notes[note_id]
        return None

    def find_by_tag(self, tag):
        """Yield copies of notes with the given tag, one by one.
        Notes deleted during the search are skipped.
        If a text changes before its note is reached, the new text is returned."""
        note_ids = list(self.notes)
        for note_id in note_ids:
            if note_id not in self.notes:
                continue
            note = self.notes[note_id]
            if tag in note.tags:
                yield deepcopy(note)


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

result = storage.update_text(1, "# New plan")
result.tags.append("changed")
print(result)
print(storage.get_note(1))

print("\n1. update: missing note is rejected")
storage2 = NoteStorage()
note1 = storage2.make_note("do something", "# Really important", ["urgent"])
note2 = storage2.make_note("do something2", "# Really important2", ["home"])
try:
    storage2.update_text(88, "MJ")
except NoteNotFoundError as err:
    print(err)

print("\n2. update: duplicate text is rejected")
try:
    storage2.update_text(1, "# Really important2")
except DuplicateNoteError as err:
    print(err)

print("\n3. update: same text is allowed")
try:
    storage2.update_text(1, "# Really important")
    print("all good")
except DuplicateNoteError as err:
    print(err)

print("\n4. delete: id is not reused")
storage3 = NoteStorage()
note1 = storage3.make_note("do something", "# Really important", ["urgent"])
note2 = storage3.make_note("do something2", "# Really important2", ["home"])
note3 = storage3.make_note("do something3", "# Really important3", ["urgent3"])
storage3.delete_note(3)
print(storage3.make_note("do something3", "# Really important3", ["urgent3"]))

print("\n5. search: all notes with the tag")
storage4 = NoteStorage()
note1 = storage4.make_note("do something11", "# Really important", ["work"])
note2 = storage4.make_note("do something22", "# Really important2", ["work"])
note3 = storage4.make_note("do something33", "# Really important3", ["work"])
print(list(storage4.find_by_tag("work")))

print("\n6. search: unknown tag gives nothing")
print(list(storage4.find_by_tag("music")))

print("\n7. search: changing a result does not change the storage")
for note in storage4.find_by_tag("work"):
    note.text = "измененный текст"
print(storage4.get_note(1).text)

print("\n8. search: note deleted during the search is skipped")
for note in storage4.find_by_tag("work"):
    print(note.note_id)
    if note.note_id == 1:
        storage4.delete_note(3)

print("\n9. search: deleting every found note is safe")
storage5 = NoteStorage()
storage5.make_note("note 1", "text 1", ["work"])
storage5.make_note("note 2", "text 2", ["work"])
for note in storage5.find_by_tag("work"):
    storage5.delete_note(note.note_id)
print(list(storage5.find_by_tag("work")))
