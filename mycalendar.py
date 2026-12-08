import tkinter as tk
from tkinter import ttk, messagebox
import jdatetime
from datetime import datetime
from hijridate import Hijri, Gregorian


class BaseTool:
    def validate_integer(self, value):
        try:
            return int(value)
        except:
            return None

    def check_n_and_restart(self, value):
        if str(value).lower() == "n":
            self.app.restart_app()
            return True
        return False

    def show_error(self, text="مقدار نامعتبر است"):
        messagebox.showerror("خطا", text)


class PersianCalendar:
    months = ["فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد",
              "شهریور", "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند"]

    week = ["شنبه", "یکشنبه", "دوشنبه",
            "سه شنبه", "چهارشنبه", "پنجشنبه", "جمعه"]

    def is_kabise(self, year):
        if year % 33 in [1, 5, 9, 13, 17, 22, 26, 30]:
            return True
        return False

    def month_name(self, month):
        return self.months[month-1]

    def days_month(self, year, month):
        if 1 <= month <= 6:
            return 31

        elif 7 <= month <= 11:
            return 30

        elif month == 12:
            return 30 if self.is_kabise(year) else 29

        else:
            return None

    def day_week(self, year, month, day):
        i = 1206
        total_days = 0
        while i <= year:
            if i < year:
                total_days += 366 if self.is_kabise(i) else 365
            elif i == year:
                for m in range(1, month):
                    total_days += self.days_month(year, m)
                total_days += day

            i += 1
        return self.week[(total_days + 4) % 7]


class CalendarView(BaseTool, PersianCalendar):
    def __init__(self, tabs, app):
        self.frame = ttk.Frame(tabs)
        self.calendar_tab()
        self.app = app

    def calendar_tab(self):
        title = tk.Label(
            self.frame,
            text="تقویم شمسی",
            font=("B titr", 18)
        )
        title.pack(pady=(10, 15))

        now = tk.Label(
            self.frame,
            text=str(jdatetime.date.today().strftime("%Y/%m/%d")),
            font=("B zar", 20, "bold")
        )
        now.pack(pady=(0, 15))

        input_tab = tk.Frame(self.frame)
        input_tab.pack()

        tk.Label(
            input_tab,
            text="سال:"
        ).grid(row=0, column=0)

        self.year_entry = tk.Entry(input_tab)
        self.year_entry.grid(row=0, column=1)

        tk.Label(
            input_tab,
            text="ماه:"
        ).grid(row=1, column=0)

        self.month_entry = tk.Entry(input_tab)
        self.month_entry.grid(row=1, column=1)

        tk.Label(
            input_tab,
            text="روز:"
        ).grid(row=2, column=0)

        self.day_entry = tk.Entry(input_tab)
        self.day_entry.grid(row=2, column=1)

        button1 = tk.Button(
            self.frame,
            text="نمایش تقویم",
            command=self.show_calendar
        )

        button1.pack(pady=(10, 0))

        button2 = tk.Button(
            self.frame,
            text="امروز",
            command=self.show_today
        )

        button2.pack(pady=(5, 15))

        self.table_data = tk.Frame(self.frame)

        self.table_data.pack()

    def show_calendar(self):

        year = self.validate_integer(self.year_entry.get())
        month = self.validate_integer(self.month_entry.get())
        day = self.validate_integer(self.day_entry.get())

        if any([
            self.check_n_and_restart(self.year_entry.get()),
            self.check_n_and_restart(self.month_entry.get()),
            self.check_n_and_restart(self.day_entry.get())
        ]):
            return

        if year is None or month is None or day is None:
            self.show_error("مقدار نامعتبر است")
            return

        if not (1206 <= year <= 1498):
            self.show_error("سال باید بین 1206 تا 1498 باشد")
            return

        if not (1 <= month <= 12):
            self.show_error("ماه نامعتبر است")
            return

        if not (1 <= day <= self.days_month(year, month)):
            self.show_error("روز نامعتبر است")
            return

        self.draw_calendar(year, month, day)

    def show_today(self):
        today = jdatetime.date.today()

        self.year_entry.delete(0, tk.END)
        self.year_entry.insert(0, today.year)

        self.month_entry.delete(0, tk.END)
        self.month_entry.insert(0, today.month)

        self.day_entry.delete(0, tk.END)
        self.day_entry.insert(0, today.day)

        self.draw_calendar(today.year, today.month, today.day)

    def draw_calendar(self, year, month, day):
        for anything in self.table_data.winfo_children():
            anything.destroy()

        is_leap = "سال کبیسه است" if self.is_kabise(year) else "سال کبیسه نیست"

        title = tk.Label(
            self.table_data,
            text=f"{self.month_name(month)} {year} - {is_leap}",
            font=("B zar", 16, "bold")
        )

        title.grid(
            row=0,
            column=0,
            columnspan=7,
            pady=5
        )

        # سر جدول هفته
        for i, d in enumerate(self.week):

            label = tk.Label(
                self.table_data,
                text=d,
                font=("B azr", 12, "bold"),
                fg="blue",
                bg="lightgray",
                width=8,
                relief="solid"
            )

            label.grid(row=1, column=i)

        # جدول چینش روزهای ماه
        start = self.week.index(self.day_week(year, month, 1))

        row = 2
        col = start

        if 1 <= month <= 3:
            season = "#D5FBDE"
        elif 4 <= month <= 6:
            season = "#FED9D9"
        elif 7 <= month <= 9:
            season = "#FDE6BA"
        else:
            season = "#C7E6FF"

        for d in range(1, self.days_month(year, month)+1):
            if d == day:
                color = "orange"
                mod = "underline bold"
            elif col == 5 or col == 6:
                color = "red"
                mod = "bold"
            else:
                color = "black"
                mod = "bold"

            label = tk.Label(
                self.table_data,
                text=str(d),
                width=6,
                height=1,
                fg=color,
                bg=season,
                font=("B zar", 14, mod),
                relief="solid"
            )
            label.grid(row=row, column=col)

            col += 1

            if col == 7:
                col = 0
                row += 1


class AgeCalculator(PersianCalendar):
    today_date = jdatetime.date.today()

    def compute_age(self, birthday):
        today_date = jdatetime.date.today()

        years = today_date.year - birthday.year
        months = today_date.month - birthday.month
        days = today_date.day - birthday.day

        if days < 0:
            months -= 1
            days += 30

        if months < 0:
            years -= 1
            months += 12

        return years, months, days

    def passed_days(self, birthday):
        total_days = 0

        if birthday.year == self.today_date.year:
            for m in range(birthday.month, self.today_date.month):
                total_days += self.days_month(birthday.year, m)
        else:
            for m in range(birthday.month, 13):
                total_days += self.days_month(birthday.year, m)

            for y in range(birthday.year + 1, self.today_date.year):
                for m in range(1, 13):
                    total_days += self.days_month(y, m)

            for m in range(1, self.today_date.month):
                total_days += self.days_month(self.today_date.year, m)

        total_days -= birthday.day
        total_days += self.today_date.day

        return total_days


class AgeView(BaseTool, PersianCalendar):
    def __init__(self, tabs, app):
        self.age = AgeCalculator()
        self.frame = ttk.Frame(tabs)
        self.age_tab()
        self.app = app

    def age_tab(self):
        title1 = tk.Label(
            self.frame,
            text="محاسبه سن",
            font=("B titr", 18)
        )
        title1.pack(pady=(10, 15))

        title2 = tk.Label(
            self.frame,
            text="تاریخ تولد خود را وارد کنید:",
            font=("B zar", 18)
        )
        title2.pack(pady=(10, 15))

        input_tab = tk.Frame(self.frame)
        input_tab.pack()

        tk.Label(
            input_tab,
            text="سال تولد"
        ).grid(row=0, column=0)

        self.year_entry = tk.Entry(input_tab)
        self.year_entry.grid(row=0, column=1)

        tk.Label(
            input_tab,
            text="ماه تولد"
        ).grid(row=1, column=0)

        self.month_entry = tk.Entry(input_tab)
        self.month_entry.grid(row=1, column=1)

        tk.Label(
            input_tab,
            text="روز تولد"
        ).grid(row=2, column=0)

        self.day_entry = tk.Entry(input_tab)
        self.day_entry.grid(row=2, column=1)

        tk.Button(
            self.frame,
            text="محاسبه",
            font=("B zar", 12, "bold"),
            command=self.compute
        ).pack(pady=(10, 0))

        self.show_age = tk.Label(self.frame)
        self.show_age.pack()

    def compute(self):
        year = self.validate_integer(self.year_entry.get())
        month = self.validate_integer(self.month_entry.get())
        day = self.validate_integer(self.day_entry.get())

        if any([
            self.check_n_and_restart(self.year_entry.get()),
            self.check_n_and_restart(self.month_entry.get()),
            self.check_n_and_restart(self.day_entry.get())
        ]):
            return

        if year is None or month is None or day is None:
            self.show_error("مقدار نامعتبر است")
            return

        if not (1 <= year <= jdatetime.date.today().year):
            self.show_error("سال باید بین 1 تا سال فعلی باشد")
            return

        if not (1 <= month <= 12):
            self.show_error("ماه نامعتبر است")
            return

        if not (1 <= day <= self.days_month(year, month)):
            self.show_error("روز نامعتبر است")
            return
        if jdatetime.date(year, month, day) > jdatetime.date.today():
            self.show_error("تاریخ تولد نمی‌تواند بعد از امروز باشد")
            return

        birth = jdatetime.date(year, month, day)

        age = self.age.compute_age(birth)
        days = self.age.passed_days(birth)
        week = self.age.day_week(birth.year, birth.month, birth.day)

        text = (f"سن: {age[0]} سال {age[1]} ماه {age[2]} روز\n"
                f"روز تولد: {week}\n"
                f"تعداد روزهای گذشته': {days}"
                )

        self.show_age.config(text=text, font=("B zar", 20, "bold"))

    def draw_age_box(self):
        today = jdatetime.date.today()
        # birth = jdatetime.date(year, month, day)


class DateConverterCore:
    def shamsi_to_miladi(self, year, month, day):
        date = jdatetime.date(year, month, day)
        return date.togregorian()

    def shamsi_to_islami(self, year, month, day):
        miladi = self.shamsi_to_miladi(year, month, day)
        dete = Gregorian(miladi.year, miladi.month, miladi.day)
        return dete.to_hijri()

    def miladi_to_shamsi(self, year, month, day):
        date = datetime(year, month, day).date()
        return jdatetime.date.fromgregorian(date=date)

    def miladi_to_islami(self, year, month, day):
        date = Gregorian(year, month, day)
        return date.to_hijri()

    def islami_to_shamsi(self, year, month, day):
        miladi = self.islami_to_miladi(year, month, day)
        return jdatetime.date.fromgregorian(date=miladi)

    def islami_to_miladi(self, year, month, day):
        date = Hijri(year, month, day)
        return date.to_gregorian()

    def format_persian(self, date):
        return (f"{date.year}/{date.month}/{date.day}")

    def format_miladi(self, date):
        return (f"{date.year}-{date.month}-{date.day}")


class ConversionView(BaseTool, PersianCalendar):
    def __init__(self, tabs, app):
        self.frame = ttk.Frame(tabs)
        self.converter = DateConverterCore()
        self.app = app
        self.convert_tab()

    def convert_tab(self):
        tk.Label(
            self.frame,
            text="تبدیل تاریخ",
            font=("B titr", 18)
        ).pack(pady=10)

        self.mode = ttk.Combobox(
            self.frame,
            values=[
                "شمسی به میلادی",
                "شمسی به قمری",
                "میلادی به شمسی",
                "میلادی به قمری",
                "قمری به شمسی",
                "قمری به میلادی"
            ],
            state="readonly"
        )
        self.mode.pack()
        self.mode.current(0)

        input_tab = tk.Frame(self.frame)
        input_tab.pack(pady=10)

        tk.Label(
            input_tab,
            text="سال"
        ).grid(row=0, column=0)

        self.year = tk.Entry(input_tab)
        self.year.grid(row=0, column=1)

        tk.Label(
            input_tab,
            text="ماه"
        ).grid(row=1, column=0)

        self.month = tk.Entry(input_tab)
        self.month.grid(row=1, column=1)

        tk.Label(
            input_tab,
            text="روز"
        ).grid(row=2, column=0)

        self.day = tk.Entry(input_tab)
        self.day.grid(row=2, column=1)

        button1 = tk.Button(
            self.frame,
            text="تبدیل امروز",
            font=("B zar", 12, "bold"),
            command=self.show_today
        )
        button1.pack(pady=(10, 0))

        button2 = tk.Button(
            self.frame,
            text="تبدیل",
            font=("B zar", 12, "bold"),
            command=self.convert
        )
        button2.pack(pady=10)

        self.result = tk.Label(
            self.frame,
            text=""
        )
        self.result.pack()

    def show_today(self):
        today = jdatetime.date.today()

        self.year.delete(0, tk.END)
        self.year.insert(0, today.year)

        self.month.delete(0, tk.END)
        self.month.insert(0, today.month)

        self.day.delete(0, tk.END)
        self.day.insert(0, today.day)

        self.convert()

    def convert(self):
        year = self.validate_integer(self.year.get())
        month = self.validate_integer(self.month.get())
        day = self.validate_integer(self.day.get())

        if any([
            self.check_n_and_restart(self.year.get()),
            self.check_n_and_restart(self.month.get()),
            self.check_n_and_restart(self.day.get())
        ]):
            return

        if year is None or month is None or day is None:
            self.show_error("مقدار نامعتبر است")
            return

        if not (1206 <= year <= 2500):
            self.show_error("سال باید بین 1206 تا 2500 باشد")
            return

        if not (1 <= month <= 12):
            self.show_error("ماه نامعتبر است")
            return

        if not (1 <= day <= self.days_month(year, month)):
            self.show_error("روز نامعتبر است")
            return

        mode = self.mode.get()

        if mode == "شمسی به میلادی":
            result = self.converter.shamsi_to_miladi(year, month, day)
            text = ("میلادی:\n" + self.converter.format_miladi(result))

        elif mode == "شمسی به قمری":
            result = self.converter.shamsi_to_islami(year, month, day)
            text = ("قمری:\n" + self.converter.format_persian(result))

        elif mode == "میلادی به شمسی":
            result = self.converter.miladi_to_shamsi(year, month, day)
            text = ("شمسی:\n" + self.converter.format_persian(result))

        elif mode == "میلادی به قمری":
            result = self.converter.miladi_to_islami(year, month, day)
            text = ("قمری:\n" + self.converter.format_persian(result))

        elif mode == "قمری به شمسی":
            result = self.converter.islami_to_shamsi(year, month, day)
            text = ("شمسی:\n" + self.converter.format_persian(result))

        elif mode == "قمری به میلادی":
            result = self.converter.islami_to_miladi(year, month, day)
            text = ("میلادی:\n" + self.converter.format_miladi(result))

        self.result.config(text=text, font=("B zar", 16, "bold"))


class AppController(BaseTool):
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("تقویم")
        self.window.geometry("900x650")

        self.menu()
        self.tabs()

    def menu(self):
        menu_bar = tk.Menu(self.window)

        help_menu = tk.Menu(
            menu_bar,
            tearoff=0
        )

        help_menu.add_command(
            label="درباره برنامه",
            command=lambda:
                messagebox.showinfo(
                    "درباره",
                    "تقویم فارسی به همراه محاسبه سن و تبدیل تاریخ"
                )
        )

        menu_bar.add_cascade(
            label="راهنما",
            menu=help_menu
        )

        menu_bar.add_cascade(
            label="خروج",
            command=lambda:
                messagebox.showinfo(
                    "خروج", "خدانگهدار") and self.window.destroy()
        )

        self.window.config(menu=menu_bar)

    def tabs(self):
        navar_tabs = ttk.Notebook(self.window)

        navar_tabs.pack(
            expand=True,
            fill="both"
        )

        # تب 1
        calendar = CalendarView(navar_tabs, self)

        navar_tabs.add(calendar.frame, text="گاه‌شمار شمسی")

        # تب 2
        age = AgeView(navar_tabs, self)

        navar_tabs.add(age.frame, text="محاسبه سن")

        # تب 3
        converter = ConversionView(navar_tabs, self)

        navar_tabs.add(converter.frame, text="تبدیل تاریخ")

    def run(self):
        self.window.mainloop()

    def restart_app(self):
        self.window.destroy()
        self.__init__()
        self.run()

    def close_app(self):
        self.window.destroy()


cal = AppController()
cal.run()
