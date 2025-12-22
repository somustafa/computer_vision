from tkinter import *
from tkinter import ttk
import threading
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from emotion import emotion_meme, emotion_history
import warnings
warnings.filterwarnings("ignore")
import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'  # TensorFlow info/warning-ləri söndür
import warnings
warnings.filterwarnings("ignore")  # Keras/TensorFlow warning-ləri söndür





master = Tk()
master.title("User Info")
master.geometry("300x250")  

gender = StringVar()

# Labels və Entry-lər
gender_label = Label(master, text="Select Gender:")
gender_label.grid(row=0, column=0, sticky=W, padx=10, pady=5)

male_rb = Radiobutton(master, text="Male", variable=gender, value="Male")
female_rb = Radiobutton(master, text="Female", variable=gender, value="Female")
male_rb.grid(row=1, column=0, sticky=W, padx=20)
female_rb.grid(row=2, column=0, sticky=W, padx=20)

name_label = Label(master, text="First Name")
surname_label = Label(master, text="Last Name")
name_entry = Entry(master)
surname_entry = Entry(master)
name_label.grid_remove()
surname_label.grid_remove()
name_entry.grid_remove()
surname_entry.grid_remove()

meme_mode = BooleanVar()  # Meme ON/OFF state
meme_cb = Checkbutton(master, text="Meme ON", variable=meme_mode)
meme_cb.grid(row=8, column=0, sticky=W, padx=10, pady=5)

def next_step():
    if gender.get() == "":
        print("Please select gender first")
        return
    name_label.grid(row=4, column=0, sticky=W, padx=10)
    name_entry.grid(row=4, column=1)
    surname_label.grid(row=5, column=0, sticky=W, padx=10)
    surname_entry.grid(row=5, column=1)

def finish():
    user_gender = gender.get().strip()
    name = name_entry.get().strip()
    surname = surname_entry.get().strip()
    meme_selected = meme_mode.get()

    if not user_gender or not name or not surname:
        print("Bütün sahələri doldurun!")
        return

    # GUI-i bağla
    master.destroy()

    # Kamera aç və emotion_meme işlət
    import threading
    t = threading.Thread(target=emotion_meme, kwargs={'show_meme': meme_selected})
    t.start()

    # Thread bitdikdən sonra Sheet update
    def wait_and_update():
        t.join()  # emotion_meme bitənə qədər gözlə
        from emotion import emotion_history
        scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
        creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scope)
        client = gspread.authorize(creds)
        sheet = client.open("emotion_data").sheet1

        all_emotions = ["happy", "sad", "neutral", "surprise", "fear", "angry"]
        counts = [emotion_history.get(em, 0) for em in all_emotions]

        # İstifadəçi məlumatları + counts
        row = [user_gender, name, surname] + counts
        sheet.append_row(row)
        print("Final emotion counts added to Google Sheet ✅")

    threading.Thread(target=wait_and_update).start()


def update_sheet_with_emotions():
    from emotion import emotion_history
    scope = [
        "https://spreadsheets.google.com/feeds",
        "https://www.googleapis.com/auth/drive"
    ]
    creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scope)
    client = gspread.authorize(creds)
    sheet = client.open("emotion_data").sheet1

    all_emotions = ["happy", "sad", "neutral", "surprise", "fear", "angry"]
    counts = [emotion_history.get(em, 0) for em in all_emotions]

    # Row format: [counts...], istəsən istifadəçi məlumatları da əlavə edə bilərsən
    sheet.append_row(counts)
    print("Final emotion counts added to Google Sheet ✅")



def upload_emotion_summary():
    if not emotion_history:
        return

    try:
        scope = [
            "https://spreadsheets.google.com/feeds",
            "https://www.googleapis.com/auth/drive"
        ]
        creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scope)
        client = gspread.authorize(creds)
        sheet = client.open("emotion_data").sheet1

        # Column-wise update
        sheet.update('A1', [list(emotion_history.keys())])  # başlıqlar
        sheet.update('A2', [list(emotion_history.values())])  # counts
        print("Emotion summary added to Google Sheet ✅")
    except Exception as e:
        print("Google Sheet error:", e)

# GUI Buttons
next_btn = ttk.Button(master, text="Next", command=next_step)
next_btn.grid(row=3, column=0, pady=10)

finish_btn = ttk.Button(master, text="Finish", command=finish)
finish_btn.grid(row=6, column=0, pady=10)

# Mainloop sonunda tkinter bağlananda emotion summary göndərmək
def on_close():
    upload_emotion_summary()
    master.destroy()

master.protocol("WM_DELETE_WINDOW", on_close)
master.mainloop()
