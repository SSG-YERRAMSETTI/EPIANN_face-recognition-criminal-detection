"""
dbHandler.py  —  GUI Page Layout Utilities
Provides reusable Tkinter page scaffolding for the EPIANN dashboard.
"""

import tkinter as tk
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# These globals are set by basicPageSetup() and used across pages
left_frame  = None
right_frame = None
heading     = None


def basicPageSetup(pages, pageNo, goBack):
    """
    Set up the standard two-column layout for a given page.
    Left column: camera/content feed.
    Right column: detected persons panel.
    """
    global left_frame, right_frame, heading

    # Back button — uses text fallback if image not found
    img_path = os.path.join(BASE_DIR, 'img', 'back.png')
    if os.path.exists(img_path):
        back_img = tk.PhotoImage(file=img_path)
        back_btn = tk.Button(
            pages[pageNo], image=back_img,
            bg='#e1e8df', bd=0, highlightthickness=0,
            activebackground='#e1e8df', command=goBack
        )
        back_btn.image = back_img
    else:
        back_btn = tk.Button(
            pages[pageNo], text='← Back',
            bg='#e1e8df', bd=0, command=goBack
        )
    back_btn.place(x=2, y=2)

    heading = tk.Label(pages[pageNo], fg='black', bg='#e1e8df',
                       font='Arial 20 bold', pady=10)
    heading.pack()

    content = tk.Frame(pages[pageNo], bg='#e1e8df', pady=20)
    content.pack(expand=True, fill='both')

    left_frame = tk.Frame(content, bg='#e1e8df')
    left_frame.grid(row=0, column=0, sticky='nsew')

    right_frame = tk.LabelFrame(
        content, text='Detected Persons',
        bg='#e1e8df', font='Arial 20 bold', bd=4,
        foreground='#2ea3ef', labelanchor='n'
    )
    right_frame.grid(row=0, column=1, sticky='nsew', padx=20, pady=20)

    content.grid_columnconfigure(0, weight=1, uniform='group1')
    content.grid_columnconfigure(1, weight=1, uniform='group1')
    content.grid_rowconfigure(0, weight=1)

    # Logo (optional)
    logo_path = os.path.join(BASE_DIR, 'img', 'logo.png')
    if os.path.exists(logo_path):
        logo = tk.PhotoImage(file=logo_path)
        logo_label = tk.Label(left_frame, image=logo, bg='#e1e8df', bd=0)
        logo_label.pack(side='bottom', padx=10, pady=10, anchor='sw')
        logo_label.image = logo
