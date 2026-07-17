import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from PIL import Image, ImageTk
import sqlite3
import os
from datetime import datetime
import requests
from io import BytesIO

# Database setup
def init_db():
    conn = sqlite3.connect('library.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            release_date TEXT,
            genre TEXT,
            synopsis TEXT,
            image_path TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

init_db()

class LibraryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Library Management System")
        self.root.geometry("900x700")
        self.current_image = None
        self.current_image_path = None
        
        self.create_menu()
        self.load_list_view()
    
    def create_menu(self):
        menu_bar = tk.Menu(self.root)
        self.root.config(menu=menu_bar)
        
        file_menu = tk.Menu(menu_bar, tearoff=0)
        menu_bar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Add Book", command=self.show_add_book_form)
        file_menu.add_command(label="List View", command=self.load_list_view)
        file_menu.add_command(label="Grid View", command=self.load_grid_view)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
    
    def clear_window(self):
        for widget in self.root.winfo_children():
            if not isinstance(widget, tk.Menu):
                widget.destroy()
    
    def show_add_book_form(self):
        self.clear_window()
        frame = ttk.Frame(self.root, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text="Add New Book", font=("Arial", 16, "bold")).pack(pady=10)
        
        ttk.Label(frame, text="Title:").pack(anchor=tk.W)
        title_entry = ttk.Entry(frame, width=50)
        title_entry.pack(fill=tk.X, pady=5)
        
        ttk.Label(frame, text="Author:").pack(anchor=tk.W)
        author_entry = ttk.Entry(frame, width=50)
        author_entry.pack(fill=tk.X, pady=5)
        
        ttk.Label(frame, text="Release Date (YYYY-MM-DD):").pack(anchor=tk.W)
        date_entry = ttk.Entry(frame, width=50)
        date_entry.pack(fill=tk.X, pady=5)
        
        ttk.Label(frame, text="Genre:").pack(anchor=tk.W)
        genre_entry = ttk.Entry(frame, width=50)
        genre_entry.pack(fill=tk.X, pady=5)
        
        ttk.Label(frame, text="Synopsis:").pack(anchor=tk.W)
        synopsis_text = tk.Text(frame, height=5, width=50)
        synopsis_text.pack(fill=tk.BOTH, expand=True, pady=5)
        
        image_frame = ttk.LabelFrame(frame, text="Book Cover Image", padding="10")
        image_frame.pack(fill=tk.X, pady=10)
        
        image_display = ttk.Label(image_frame, text="No image selected", background="lightgray", height=10)
        image_display.pack(fill=tk.BOTH, expand=True)
        
        button_frame = ttk.Frame(image_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        def upload_image():
            file_path = filedialog.askopenfilename(filetypes=[("Image Files", "*.png *.jpg *.jpeg *.gif")])
            if file_path:
                self.current_image_path = file_path
                self.show_image_crop_preview(file_path, image_display)
        
        def fetch_from_web():
            url = simpledialog.askstring("Fetch Image", "Enter image URL:")
            if url:
                try:
                    response = requests.get(url)
                    img = Image.open(BytesIO(response.content))
                    img.save("temp_image.png")
                    self.current_image_path = "temp_image.png"
                    self.show_image_crop_preview("temp_image.png", image_display)
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to fetch image: {str(e)}")
        
        ttk.Button(button_frame, text="Upload Image", command=upload_image).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Fetch from Web", command=fetch_from_web).pack(side=tk.LEFT, padx=5)
        
        def save_book():
            if not title_entry.get() or not author_entry.get():
                messagebox.showerror("Error", "Title and Author are required!")
                return
            
            conn = sqlite3.connect('library.db')
            c = conn.cursor()
            c.execute('''
                INSERT INTO books (title, author, release_date, genre, synopsis, image_path)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                title_entry.get(),
                author_entry.get(),
                date_entry.get(),
                genre_entry.get(),
                synopsis_text.get("1.0", tk.END),
                self.current_image_path
            ))
            conn.commit()
            conn.close()
            messagebox.showinfo("Success", "Book added successfully!")
            self.load_list_view()
        
        button_frame2 = ttk.Frame(frame)
        button_frame2.pack(fill=tk.X, pady=10)
        ttk.Button(button_frame2, text="Save Book", command=save_book).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame2, text="Cancel", command=self.load_list_view).pack(side=tk.LEFT, padx=5)
    
    def show_image_crop_preview(self, image_path, display_label):
        try:
            img = Image.open(image_path)
            img.thumbnail((300, 300), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            display_label.config(image=photo, text="")
            display_label.image = photo
            self.current_image = img
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load image: {str(e)}")
    
    def load_list_view(self):
        self.clear_window()
        frame = ttk.Frame(self.root, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text="Library - List View", font=("Arial", 16, "bold")).pack(pady=10)
        
        columns = ("ID", "Title", "Author", "Genre", "Release Date")
        tree = ttk.Treeview(frame, columns=columns, height=15)
        tree.column("#0", width=0, stretch=tk.NO)
        tree.column("ID", anchor=tk.CENTER, width=40)
        tree.column("Title", anchor=tk.W, width=200)
        tree.column("Author", anchor=tk.W, width=150)
        tree.column("Genre", anchor=tk.W, width=100)
        tree.column("Release Date", anchor=tk.CENTER, width=100)
        
        tree.heading("#0", text="", anchor=tk.W)
        tree.heading("ID", text="ID")
        tree.heading("Title", text="Title")
        tree.heading("Author", text="Author")
        tree.heading("Genre", text="Genre")
        tree.heading("Release Date", text="Release Date")
        
        conn = sqlite3.connect('library.db')
        c = conn.cursor()
        c.execute('SELECT id, title, author, genre, release_date FROM books ORDER BY id DESC')
        books = c.fetchall()
        conn.close()
        
        for book in books:
            tree.insert("", 0, values=book)
        
        tree.pack(fill=tk.BOTH, expand=True, pady=10)
        
        def view_details():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Warning", "Please select a book!")
                return
            item = tree.item(selected[0])
            book_id = item['values'][0]
            self.show_book_details(book_id)
        
        def delete_book():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Warning", "Please select a book!")
                return
            item = tree.item(selected[0])
            book_id = item['values'][0]
            
            if messagebox.askyesno("Confirm", "Delete this book?"):
                conn = sqlite3.connect('library.db')
                c = conn.cursor()
                c.execute('DELETE FROM books WHERE id=?', (book_id,))
                conn.commit()
                conn.close()
                messagebox.showinfo("Success", "Book deleted!")
                self.load_list_view()
        
        button_frame = ttk.Frame(frame)
        button_frame.pack(fill=tk.X, pady=10)
        ttk.Button(button_frame, text="Add Book", command=self.show_add_book_form).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="View Details", command=view_details).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Delete", command=delete_book).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Grid View", command=self.load_grid_view).pack(side=tk.LEFT, padx=5)
    
    def load_grid_view(self):
        self.clear_window()
        frame = ttk.Frame(self.root, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text="Library - Grid View", font=("Arial", 16, "bold")).pack(pady=10)
        
        conn = sqlite3.connect('library.db')
        c = conn.cursor()
        c.execute('SELECT id, title, author, image_path FROM books ORDER BY id DESC')
        books = c.fetchall()
        conn.close()
        
        canvas_frame = ttk.Frame(frame)
        canvas_frame.pack(fill=tk.BOTH, expand=True)
        
        canvas = tk.Canvas(canvas_frame, bg="white")
        scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.VERTICAL, command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        for i, (book_id, title, author, image_path) in enumerate(books):
            card_frame = ttk.LabelFrame(scrollable_frame, text=title, padding="10")
            card_frame.grid(row=i//3, column=i%3, padx=10, pady=10, sticky="nsew")
            
            if image_path and os.path.exists(image_path):
                try:
                    img = Image.open(image_path)
                    img.thumbnail((150, 200), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(img)
                    img_label = ttk.Label(card_frame, image=photo)
                    img_label.image = photo
                    img_label.pack()
                except:
                    ttk.Label(card_frame, text="No Image").pack()
            else:
                ttk.Label(card_frame, text="No Image").pack()
            
            ttk.Label(card_frame, text=f"Author: {author}", font=("Arial", 9)).pack(anchor=tk.W)
            
            def create_view_cmd(bid):
                return lambda: self.show_book_details(bid)
            
            ttk.Button(card_frame, text="View Details", command=create_view_cmd(book_id)).pack(pady=5)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        button_frame = ttk.Frame(frame)
        button_frame.pack(fill=tk.X, pady=10)
        ttk.Button(button_frame, text="Add Book", command=self.show_add_book_form).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="List View", command=self.load_list_view).pack(side=tk.LEFT, padx=5)
    
    def show_book_details(self, book_id):
        self.clear_window()
        frame = ttk.Frame(self.root, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        conn = sqlite3.connect('library.db')
        c = conn.cursor()
        c.execute('SELECT * FROM books WHERE id=?', (book_id,))
        book = c.fetchone()
        conn.close()
        
        if not book:
            messagebox.showerror("Error", "Book not found!")
            self.load_list_view()
            return
        
        id, title, author, release_date, genre, synopsis, image_path, created_at = book
        
        ttk.Label(frame, text=title, font=("Arial", 18, "bold")).pack(pady=10)
        
        detail_frame = ttk.Frame(frame)
        detail_frame.pack(fill=tk.BOTH, expand=True)
        
        image_frame = ttk.LabelFrame(detail_frame, text="Book Cover", padding="10")
        image_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10)
        
        if image_path and os.path.exists(image_path):
            try:
                img = Image.open(image_path)
                img.thumbnail((250, 350), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                img_label = ttk.Label(image_frame, image=photo)
                img_label.image = photo
                img_label.pack()
            except:
                ttk.Label(image_frame, text="Failed to load image").pack()
        else:
            ttk.Label(image_frame, text="No image available").pack()
        
        info_frame = ttk.LabelFrame(detail_frame, text="Book Information", padding="10")
        info_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10)
        
        ttk.Label(info_frame, text=f"Author: {author}", font=("Arial", 11)).pack(anchor=tk.W, pady=5)
        ttk.Label(info_frame, text=f"Genre: {genre}", font=("Arial", 11)).pack(anchor=tk.W, pady=5)
        ttk.Label(info_frame, text=f"Release Date: {release_date}", font=("Arial", 11)).pack(anchor=tk.W, pady=5)
        
        ttk.Label(info_frame, text="Synopsis:", font=("Arial", 11, "bold")).pack(anchor=tk.W, pady=(10, 5))
        synopsis_text = tk.Text(info_frame, height=10, width=40)
        synopsis_text.pack(fill=tk.BOTH, expand=True)
        synopsis_text.insert("1.0", synopsis)
        synopsis_text.config(state=tk.DISABLED)
        
        button_frame = ttk.Frame(frame)
        button_frame.pack(fill=tk.X, pady=10)
        ttk.Button(button_frame, text="Back", command=self.load_list_view).pack(side=tk.LEFT, padx=5)

if __name__ == "__main__":
    root = tk.Tk()
    app = LibraryApp(root)
    root.mainloop()
