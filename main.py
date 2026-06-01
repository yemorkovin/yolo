import customtkinter as ctk
import cv2
from PIL import Image
import torch
from collections import Counter
from yolo_en_to_ru import yolo26_en_to_ru
from ultralytics.utils.plotting import colors
from utils import update_objects_list, save_note_to_object

from ultralytics import YOLO


class CameraApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title('YOLO Camera App')
        self.geometry('800x600')
        self.json_filename = 'notes.json'

        self.cap = cv2.VideoCapture(0)

        self.cam_w = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.cam_h = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        if self.cam_w == 0 or self.cam_h == 0:
            self.cam_w, self.cam_h = 640, 480

        self.model = YOLO('yolo26n.pt')
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        self.model.to(self.device)
        self.current_objects = []

        print(f"Модель загружена на устройство: {self.model.device}")

        if not self.cap.isOpened():
            print('Ошибка: Камера не найдена')
            return

        self.create_widgets()

        self.update_frame()
        self.objects_loop()

    def create_widgets(self):
        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.video_frame = ctk.CTkFrame(self)
        self.video_frame.grid(row=0, column=0, padx=(20, 10), pady=20, sticky="nsew")
        self.video_frame.rowconfigure(0, weight=1)
        self.video_frame.grid_columnconfigure(0, weight=1)

        self.video_label = ctk.CTkLabel(self.video_frame, text="", fg_color="black")
        self.video_label.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")

        self.right_frame = ctk.CTkFrame(self)
        self.right_frame.grid(row=0, column=1, padx=(10, 20), pady=20, sticky="nsew")
        self.right_frame.grid_rowconfigure(1, weight=1)
        self.right_frame.grid_columnconfigure(0, weight=1)

        self.objects_listbox = ctk.CTkScrollableFrame(self.right_frame)
        self.objects_listbox.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")

    def clear_frame(self, frame):
        for widget in frame.winfo_children():
            widget.destroy()

    def update_objects_list(self):
        self.clear_frame(self.objects_listbox)

        if self.current_objects:
            object_counts = Counter(self.current_objects)

            for object_, count in object_counts.items():
                object_name = object_[0]
                color = object_[1]

                object_name_ru = yolo26_en_to_ru.get(object_name, object_name)
                class_name = f'{object_name_ru} ({count})'

                btn_item = ctk.CTkButton(
                    self.objects_listbox,
                    text=class_name,
                    command=lambda m=object_name_ru: self.click_btn(m),
                    fg_color=color
                )
                btn_item.pack(padx=5, pady=5, fill='x')

    def objects_loop(self):
        self.update_objects_list()
        self.after(3000, self.objects_loop)

    def update_frame(self):
        ret, frame = self.cap.read()
        if ret:
            results = self.model(frame, device=self.device, verbose=False)

            detected_objects = []
            if results[0].boxes is not None:
                for box in results[0].boxes:
                    class_id = int(box.cls[0])
                    object_name = self.model.names[class_id]

                    rgb = colors(class_id, bgr=False)
                    class_color = f"#{int(rgb[0]):02x}{int(rgb[1]):02x}{int(rgb[2]):02x}"

                    detected_objects.append((object_name, class_color))

            self.current_objects = detected_objects

            annotated_frame = results[0].plot()
            annotated_frame = cv2.cvtColor(annotated_frame, cv2.COLOR_BGR2RGB)

            img = Image.fromarray(annotated_frame)

            label_w = self.video_label.winfo_width()
            label_h = self.video_label.winfo_height()

            if label_w < 10 or label_h < 10:
                label_w, label_h = 500, 400

            scaling_factor = min(label_w / self.cam_w, label_h / self.cam_h)
            new_w = int(self.cam_w * scaling_factor)
            new_h = int(self.cam_h * scaling_factor)

            ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(new_w, new_h))
            self.video_label.configure(image=ctk_img)
            self.video_label._image = ctk_img

        self.after(20, self.update_frame)

    def click_btn(self, class_name):
        modal_add_note = ctk.CTkToplevel()
        modal_add_note.geometry('500x400')
        modal_add_note.resizable(False, False)
        modal_add_note.grab_set()

        title_label = ctk.CTkLabel(modal_add_note, text=f'Заметка об объекте: {class_name}',
                                   font=('Arial', 16, 'bold'))
        title_label.pack(pady=(10, 10))

        notes_frame = ctk.CTkFrame(modal_add_note)
        notes_frame.pack(pady=5, padx=20, fill='both', expand=True)
        notes_frame.grid_columnconfigure(0, weight=1)
        notes_frame.grid_columnconfigure(1, weight=1)
        notes_frame.grid_rowconfigure(0, weight=1)

        list_notes = ctk.CTkScrollableFrame(notes_frame, height=200)
        list_notes.grid(row=0, column=0, padx=5, pady=5, sticky='nsew')

        update_objects_list(list_notes, class_name)

        text_entry = ctk.CTkTextbox(notes_frame, height=200)
        text_entry.grid(row=0, column=1, padx=5, pady=5, sticky='nsew')

        button_add = ctk.CTkButton(
            modal_add_note,
            text='Сохранить заметку',
            command=lambda: save_note_to_object(class_name, text_entry, list_notes)
        )
        button_add.pack(pady=10)


ctk.set_appearance_mode('dark')
ctk.set_default_color_theme('blue')

app = CameraApp()
app.mainloop()
