import datetime
import json
import customtkinter as ctk
import os
from config import json_filename

def update_objects_list(list_notes, class_name):
    for widget in list_notes.winfo_children():
        widget.destroy()

    notes = list(set(get_notes(class_name)))
    for note_text, note_date in notes:
        note_frame = ctk.CTkFrame(list_notes)
        note_frame.pack(pady=5, padx=20, fill='x')

        note_button = ctk.CTkButton(note_frame, text=f'{note_text[:10]}...\n ({note_date})')
        note_button.pack(pady=5, padx=20, fill='x')

        remove_button = ctk.CTkButton(
            note_frame,
            text='Удалить',
            bg_color='red',
            hover_color='#f0f',
            command=lambda t=note_text, d=note_date: remove_note(t, d, class_name, list_notes)
        )
        remove_button.pack(pady=5, padx=20, fill='x')


def remove_note(text, date, class_name, list_notes):
    notes = get_notes(class_name)

    updated_notes = []
    for note in notes:
        if not (note[0] == text and note[1] == date):
            updated_notes.append({
                'text': note[0],
                'timestamp': note[1]
            })

    update_notes_to_json(class_name, updated_notes)
    update_objects_list(list_notes, class_name)


def update_notes_to_json(class_name, notes):
    if os.path.exists(json_filename):
        with open(json_filename, 'r', encoding='utf-8') as f:
            data_objects = json.load(f)
    else:
        data_objects = {}

    if class_name not in data_objects:
        data_objects[class_name] = {}

    data_objects[class_name]['notes'] = notes

    with open(json_filename, 'w', encoding='utf-8') as f:
        json.dump(data_objects, f, indent=4, ensure_ascii=False)


def get_notes(object_name):
    notes = []
    if os.path.exists(json_filename):
        with open(json_filename, 'r', encoding='utf-8') as f:
            data_objects = json.load(f)

        if object_name in data_objects and 'notes' in data_objects[object_name]:
            for note in data_objects[object_name]['notes']:
                notes.append((note['text'], note['timestamp']))
    return notes


def save_note_to_object(class_name, text_entry, list_notes):
    text = text_entry.get('1.0', 'end-1c').strip()
    if not text:
        return

    note = {
        'text': text,
        'timestamp': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }

    if os.path.exists(json_filename):
        with open(json_filename, 'r', encoding='utf-8') as f:
            data_objects = json.load(f)
    else:
        data_objects = {}

    if class_name not in data_objects:
        data_objects[class_name] = {'notes': []}

    data_objects[class_name]['notes'].append(note)

    with open(json_filename, 'w', encoding='utf-8') as f:
        json.dump(data_objects, f, indent=4, ensure_ascii=False)

    update_objects_list(list_notes, class_name)
