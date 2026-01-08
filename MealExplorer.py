from tkinter import *
from tkinter import messagebox
import requests
from PIL import Image, ImageTk
from io import BytesIO

class MealApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Meal Explorer")
        self.root.geometry("1050x550")
        self.root.configure(bg="#FFF0F5")

        self.meals = {}
        self.layout()
    def layout(self):
        Label(self.root, text="Meal Explorer", font=("Comic Sans MS", 25, "bold"),
            bg="#FFF0F5", fg="#6D597A", pady=15).pack()
        
        main_frame = Frame(self.root, bg="#FFF0F5")
        main_frame.pack(fill=BOTH, expand=True, padx=10, pady=10)
        #left frame
        left_frame = Frame(main_frame, bg="#FADADD", padx=10, pady=10)
        left_frame.pack(side=LEFT, fill=Y)

        Label(left_frame, text="Menu Options", font=("Arial", 12, "bold"),
            bg="#FADADD", fg="#4A4E69").pack(pady=(0, 10))
        Button(left_frame, text="View Menu", bg="#B5838D", fg="white",
            command=self.view_menu).pack(fill=X, pady=5)
        
        Label(left_frame, text="Search Meal", bg="#FADADD").pack(anchor="w", pady=(10, 0))
        self.search_entry = Entry(left_frame, width=22)
        self.search_entry.pack(pady=4)
        Button(left_frame, text="Search", bg="#FFB4A2", command=self.search_meal).pack(fill=X, pady=5)

        Button(left_frame, text="Random Meal", bg="#B5838D", fg="white",
            command=self.random_meal).pack(fill=X, pady=5)

        Label(left_frame, text="Filter by Ingredient", bg="#FADADD").pack(anchor="w", pady=(10, 0))
        self.filter_entry = Entry(left_frame, width=22)
        self.filter_entry.pack(pady=4)
        Button(left_frame, text="Filter", bg="#FFB4A2", command=self.filter_meal).pack(fill=X, pady=5)
        #middle frame
        middle_frame = Frame(main_frame, bg="#FFF0F5", padx=10, pady=10)
        middle_frame.pack(side=LEFT, fill=BOTH, expand=False)

        Label(middle_frame, text="Available Meals", font=("Arial", 12, "bold"),
            bg="#FFF0F5", fg="#6D597A").pack(anchor="w")

        list_frame = Frame(middle_frame)
        list_frame.pack(fill=BOTH, expand=True, pady=5)
        scrollbar = Scrollbar(list_frame)
        scrollbar.pack(side=RIGHT, fill=Y)
        self.meal_listbox = Listbox(list_frame, yscrollcommand=scrollbar.set,height=18,width=40)
        self.meal_listbox.pack(side=LEFT, fill=BOTH, expand=True)
        scrollbar.config(command=self.meal_listbox.yview)
        self.meal_listbox.bind("<<ListboxSelect>>", self.show_meal_details)

        #right frame
        right_frame = Frame(main_frame, bg="#FFF0F5", padx=10, pady=10)
        right_frame.pack(side=RIGHT, fill=BOTH, expand=True)

        Label(right_frame, text="Recipe Details", font=("Arial", 12, "bold"), 
            bg="#FFF0F5", fg="#6D597A").pack(anchor="w")

        details_frame = Frame(right_frame)
        details_frame.pack(fill=BOTH, expand=True, pady=5)
        details_scrollbar = Scrollbar(details_frame)
        details_scrollbar.pack(side=RIGHT, fill=Y)
        self.details_text = Text(details_frame, wrap=WORD, yscrollcommand=details_scrollbar.set,
            height=18, bg="white")
        self.details_text.pack(side=LEFT, fill=BOTH, expand=True)
        details_scrollbar.config(command=self.details_text.yview)

    def view_menu(self):
        self.load_meals("https://www.themealdb.com/api/json/v1/1/search.php?f=a")

    def search_meal(self):
        query = self.search_entry.get().strip()
        if not query:
            messagebox.showwarning("Input required", "Please enter a meal name.")
            return
        self.load_meals(f"https://www.themealdb.com/api/json/v1/1/search.php?s={query}")
    def random_meal(self):
        response = requests.get("https://www.themealdb.com/api/json/v1/1/random.php")
        meal = response.json()["meals"][0]

        self.meal_listbox.delete(0, END)
        self.details_text.delete("1.0", END)
        self.meals.clear()
        name = meal["strMeal"]
        self.meal_listbox.insert(END, name)
        self.meals[name] = meal["idMeal"]
        self.display_meal(meal)

    def filter_meal(self):
        ingredient = self.filter_entry.get().strip()
        if not ingredient:
            messagebox.showwarning("Input Required", "Please enter an ingredient.")
            return
        self.load_meals(f"https://www.themealdb.com/api/json/v1/1/filter.php?i={ingredient}")

    def load_meals(self, url):
        response = requests.get(url)
        data = response.json()
        self.meal_listbox.delete(0, END)
        self.details_text.delete("1.0", END)
        self.meals.clear()

        if data["meals"]:
            for meal in data["meals"]:
                name = meal["strMeal"]
                self.meal_listbox.insert(END, name)
                self.meals[name] = meal["idMeal"]
        else:
            messagebox.showinfo("No Results", "No meals found.")

    def show_meal_details(self, event):
        index = self.meal_listbox.curselection()
        if not index:
            return
        meal_name = self.meal_listbox.get(index)
        meal_id = self.meals.get(meal_name)
        response = requests.get(
            f"https://www.themealdb.com/api/json/v1/1/lookup.php?i={meal_id}")
        meal = response.json()["meals"][0]
        self.display_meal(meal)

    def display_meal(self, meal):
        self.details_text.delete("1.0", END)

        image_url = meal["strMealThumb"]
        response = requests.get(image_url)
        img_data = response.content
        image = Image.open(BytesIO(img_data))
        image = image.resize((180, 140))
        photo = ImageTk.PhotoImage(image)

        self.details_text.image = photo
        self.details_text.image_create(END, image=photo)
        self.details_text.insert(END, "\n\n")
        self.details_text.insert(END, f"Name: {meal['strMeal']}\n")
        self.details_text.insert(END, f"Category: {meal['strCategory']}\n")
        self.details_text.insert(END, f"Area: {meal['strArea']}\n\n")

        self.details_text.insert(END, "Ingredients:\n")
        for i in range(1, 21):
            ing = meal.get(f"strIngredient{i}")
            meas = meal.get(f"strMeasure{i}")
            if ing and ing.strip():
                self.details_text.insert(END, f"- {ing} ({meas})\n")
        self.details_text.insert(END, "\nInstructions:\n")
        self.details_text.insert(END, meal["strInstructions"])

if __name__ == "__main__":
    root = Tk()
    MealApp(root)
    root.mainloop()