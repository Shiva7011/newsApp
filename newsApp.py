import io
import webbrowser
import requests
from tkinter import *
from tkinter import ttk
from urllib.request import urlopen
from PIL import ImageTk, Image
from newsApp.config import API_KEY
class NewsApp:

    def __init__(self):
        self.root = None
        self.data = None
        self.load_gui()
        self.fetch_news(category="general")
        self.root.mainloop()

    def load_gui(self):
        self.root = Tk()
        self.root.geometry('350x600')
        self.root.resizable(0,0)
        self.root.title('Mera News App')
        self.root.configure(background='#121212')

        # Header Frame (Persistent Top Bar)
        self.create_header()

        # Content Frame (Cleared when switching articles or loading)
        self.content_frame = Frame(self.root, bg='#121212')
        self.content_frame.pack(expand=True, fill=BOTH)

    def create_header(self):
        header = Frame(self.root, bg='#1E272E', height=50)
        header.pack(side=TOP, fill=X)

        # Style the combobox to match the dark theme
        style = ttk.Style()
        style.theme_use('clam')
        style.configure(
            'TCombobox', 
            fieldbackground='#2C3E50', 
            background='#2C3E50', 
            foreground='white', 
            arrowcolor='white'
        )
        # Style Combobox popup listbox
        self.root.option_add('*TCombobox*Listbox.background', '#2C3E50')
        self.root.option_add('*TCombobox*Listbox.foreground', 'white')
        self.root.option_add('*TCombobox*Listbox.selectBackground', '#E74C3C')
        self.root.option_add('*TCombobox*Listbox.selectForeground', 'white')

        self.cat_var = StringVar(value="General")
        self.category_box = ttk.Combobox(
            header, 
            textvariable=self.cat_var, 
            values=["General", "Business", "Technology", "Sports", "Science", "Health", "Entertainment"], 
            state="readonly", 
            width=11,
            style='TCombobox'
        )
        self.category_box.pack(side=LEFT, padx=(10, 5), pady=10)
        self.category_box.bind("<<ComboboxSelected>>", self.on_category_change)

        self.search_var = StringVar()
        self.search_entry = Entry(
            header, 
            textvariable=self.search_var, 
            bg='#2C3E50', 
            fg='white', 
            insertbackground='white', 
            bd=0, 
            font=('Helvetica', 10), 
            width=14
        )
        self.search_entry.pack(side=LEFT, padx=5, pady=10, ipady=3)
        self.search_entry.bind("<Return>", lambda e: self.on_search())

        self.search_btn = Button(
            header, 
            text="🔍", 
            bg='#E74C3C', 
            fg='white', 
            activebackground='#C0392B', 
            activeforeground='white', 
            bd=0, 
            font=('Helvetica', 9, 'bold'), 
            cursor='hand2', 
            command=self.on_search, 
            width=3
        )
        self.search_btn.pack(side=LEFT, padx=(0, 10), pady=10)

    def on_category_change(self, event):
        category = self.cat_var.get().lower()
        self.search_var.set("")  # Clear search bar text
        self.fetch_news(category=category)

    def on_search(self):
        query = self.search_var.get().strip()
        if query:
            # Clear category selection visually
            self.category_box.set("Search")
            self.fetch_news(query=query)

    def fetch_news(self, category="general", query=None):
        # Show loading indicator in the content frame
        self.clear()
        loading_label = Label(
            self.content_frame, 
            text="Fetching latest news...", 
            bg='#121212', 
            fg='#BDC3C7', 
            justify='center'
        )
        loading_label.pack(pady=200)
        loading_label.config(font=('Helvetica', 12, 'italic'))
        self.root.update()

        try:
            if query:
                # Custom keyword search (everything endpoint)
                url = f"https://newsapi.org/v2/everything?q={requests.utils.quote(query)}&sortBy=publishedAt&language=en&apiKey={API_KEY}"
            else:
                # Category filter search (top-headlines endpoint)
                url = f"https://newsapi.org/v2/top-headlines?category={category}&language=en&apiKey={API_KEY}"

            response = requests.get(url, timeout=10)
            self.data = response.json()

            # Filter out articles that contain regional Indian script characters (Devnagari, Tamil, etc.)
            if self.data.get("status") == "ok" and self.data.get("articles"):
                filtered = []
                for article in self.data["articles"]:
                    title = article.get("title", "")
                    desc = article.get("description", "")
                    is_english = True
                    for text in (title, desc):
                        if text:
                            for char in text:
                                if 0x0900 <= ord(char) <= 0x0D7F:
                                    is_english = False
                                    break
                        if not is_english:
                            break
                    if is_english:
                        filtered.append(article)
                self.data["articles"] = filtered
            
            print("News data fetched status:", self.data.get("status", "unknown"))
            print("Number of articles (filtered):", len(self.data.get("articles", [])))

            if self.data.get("status") == "ok" and self.data.get("articles"):
                self.load_news_item(0)
            else:
                message = self.data.get("message", "No articles found matching query.")
                self.show_error_screen(message, category, query)
        except Exception as e:
            print("Failed to fetch news:", e)
            self.show_error_screen("Failed to load articles. Please check your internet connection.", category, query)

    def show_error_screen(self, message, category="general", query=None):
        self.clear()
        
        err_title = Label(self.content_frame, text="Error Loading News", bg='#121212', fg='#E74C3C', justify='center')
        err_title.pack(pady=(120, 10))
        err_title.config(font=('Helvetica', 16, 'bold'))

        err_msg = Label(self.content_frame, text=message, bg='#121212', fg='#BDC3C7', wraplength=300, justify='center')
        err_msg.pack(pady=(10, 30))
        err_msg.config(font=('Helvetica', 11))

        retry_btn = Button(
            self.content_frame, 
            text='Retry', 
            width=15, 
            height=2, 
            bg='#2C3E50', 
            fg='white', 
            activebackground='#34495E', 
            activeforeground='white', 
            bd=0, 
            font=('Helvetica', 11, 'bold'), 
            cursor='hand2', 
            command=lambda: self.fetch_news(category, query)
        )
        retry_btn.pack()

    def clear(self):
        # Clear only the content frame to keep header persistent
        for i in self.content_frame.pack_slaves():
            i.destroy()

    def load_news_item(self, index):
        self.clear()

        articles = self.data.get('articles', [])
        if not articles or index < 0 or index >= len(articles):
            self.show_error_screen("Invalid news index.")
            return

        article = articles[index]

        # Buttons Frame packed at the bottom first so it remains stable
        frame = Frame(self.content_frame, bg='#121212')
        frame.pack(side=BOTTOM, fill=X, padx=15, pady=(0, 20))

        # Previous button
        if index != 0:
            prev = Button(
                frame, 
                text='Prev', 
                height=2, 
                bg='#2C3E50', 
                fg='white', 
                activebackground='#34495E', 
                activeforeground='white', 
                bd=0, 
                font=('Helvetica', 10, 'bold'), 
                cursor='hand2', 
                command=lambda: self.load_news_item(index - 1)
            )
            prev.pack(side=LEFT, padx=5, expand=True, fill=X)

        # Read More (Primary CTA)
        read = Button(
            frame, 
            text='Read More', 
            height=2, 
            bg='#E74C3C', 
            fg='white', 
            activebackground='#C0392B', 
            activeforeground='white', 
            bd=0, 
            font=('Helvetica', 10, 'bold'), 
            cursor='hand2', 
            command=lambda: self.open_link(article.get('url', ''))
        )
        read.pack(side=LEFT, padx=5, expand=True, fill=X)

        # Next button
        if index != len(articles) - 1:
            next_btn = Button(
                frame, 
                text='Next', 
                height=2, 
                bg='#2C3E50', 
                fg='white', 
                activebackground='#34495E', 
                activeforeground='white', 
                bd=0, 
                font=('Helvetica', 10, 'bold'), 
                cursor='hand2', 
                command=lambda: self.load_news_item(index + 1)
            )
            next_btn.pack(side=LEFT, padx=5, expand=True, fill=X)

        # Image
        try:
            img_url = article.get('urlToImage')
            if img_url:
                raw_data = urlopen(img_url, timeout=5).read()
                im = Image.open(io.BytesIO(raw_data)).resize((350, 250))
                photo = ImageTk.PhotoImage(im)
            else:
                raise ValueError("No image URL provided")
        except Exception as e:
            im = Image.new('RGB', (350, 250), color='#1E272E')
            photo = ImageTk.PhotoImage(im)

        label = Label(self.content_frame, image=photo, bg='#121212')
        label.image = photo  # Keep a reference!
        label.pack(side=TOP)

        # Title/Heading
        heading = Label(
            self.content_frame, 
            text=article.get('title', 'No Title Available'), 
            bg='#121212', 
            fg='#FFFFFF', 
            wraplength=330, 
            justify='center'
        )
        heading.pack(side=TOP, pady=(15, 10))
        heading.config(font=('Helvetica', 13, 'bold'))

        # Description
        desc_text = article.get('description')
        if not desc_text:
            desc_text = "No description available."
        details = Label(
            self.content_frame, 
            text=desc_text, 
            bg='#121212', 
            fg='#BDC3C7', 
            wraplength=330, 
            justify='center'
        )
        details.pack(side=TOP, pady=(5, 15))
        details.config(font=('Helvetica', 10))

    def open_link(self, url):
        if url:
            webbrowser.open(url)

obj = NewsApp()