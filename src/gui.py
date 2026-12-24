"""Оконный журнал команды. Требуется только стандартная библиотека."""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import sqlite3
import app

BG, PANEL, FIELD = "#0e1016", "#191d27", "#272e3d"
WHITE, MUTED, RED, GREEN = "#f4f6fb", "#adb6cb", "#f04654", "#65d9ad"
TABS = ("Главная", "Состав", "Матчи", "Статистика")
ROLES = ("Керри", "Центр", "Сложная линия", "Поддержка", "Полная поддержка")


def box(parent, color=PANEL):
    return tk.Frame(parent, bg=color)


def label(parent, text, size=15, color=WHITE, bold=False):
    return tk.Label(parent, text=text, fg=color, bg=parent["bg"], anchor="w",
                    font=("Segoe UI", -size, "bold" if bold else "normal"))


def button(parent, text, command, primary=False):
    return tk.Button(parent, text=text, command=command, cursor="hand2",
                     bg=RED if primary else FIELD, fg=WHITE, activebackground="#b93248",
                     activeforeground=WHITE, relief="flat", bd=0, padx=16, pady=9,
                     font=("Segoe UI", -14, "bold"))


def entry(parent, default=""):
    widget = tk.Entry(parent, bg=FIELD, fg=WHITE, insertbackground=WHITE,
                      relief="flat", font=("Segoe UI", -16))
    widget.insert(0, default)
    widget.pack(fill="x", ipady=7, pady=(4, 12))
    return widget


def table(parent, columns, rows, height=8):
    frame = box(parent)
    frame.pack(fill="both", expand=True)
    view = ttk.Treeview(frame, columns=list(columns), show="headings",
                        selectmode="browse", height=height)
    bar = ttk.Scrollbar(frame, command=view.yview)
    view.configure(yscrollcommand=bar.set)
    if len(rows) >= height:
        bar.pack(side='right', fill='y')
    view.pack(fill="both", expand=True)
    for key, width in columns.items():
        view.column(key, width=width, minwidth=40)
        view.heading(key, text=key, anchor="w")
    view.tag_configure("alt", background="#1e2330")
    for idx, (key, values) in enumerate(rows):
        view.insert("", "end", iid=str(key), values=values, tags=("alt" if idx%2 else "row",))
    return view


def rate(n, w):
    return f"{100*w/n:.1f} %" if n else "—"


class Desktop:
    def __init__(self, root, path=app.DATABASE):
        self.root = root
        root.title("Team Manager   /   Управление киберспортивной командой")
        root.geometry("1080x700")
        root.minsize(910, 630)
        root.configure(bg=BG)
        root.option_add("*TCombobox*Listbox.font", ("Segoe UI", -15))
        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure("Treeview", background=PANEL, fieldbackground=PANEL,
                        bordercolor=PANEL, lightcolor=PANEL, darkcolor=PANEL, foreground=WHITE, rowheight=37, borderwidth=0, font=("Segoe UI",-15))
        style.map("Treeview", background=[("selected", "#65303e")], foreground=[("selected",WHITE)])
        style.configure("Treeview.Heading", foreground=MUTED, background=FIELD,
                        font=("Segoe UI",-13,"bold"), relief="flat", padding=8)
        style.map("Treeview.Heading", background=[("active",FIELD)])
        style.configure("Vertical.TScrollbar", troughcolor=PANEL, background=FIELD,
                        arrowcolor=MUTED, borderwidth=0)
        style.map("TCombobox", fieldbackground=[("readonly",FIELD)],
                  foreground=[("readonly", WHITE)],selectbackground=[("readonly",FIELD)],
                  selectforeground=[("readonly",WHITE)])
        self.real = app.connect(path)
        self.sample = app.connect(":memory:")
        app.demo(self.sample)
        self.db = self.sample if path == ':memory:' else self.real
        self.nav = box(root)
        self.nav.pack(fill="x")
        logo = tk.Canvas(self.nav, width=42, height=44, bg=PANEL, highlightthickness=0)
        logo.pack(side="left", padx=(24,4), pady=12)
        for x in (0, 14):
            logo.create_polygon(x,36,x+12,8,x+23,8,x+11,36,fill=RED)
        label(self.nav, "TEAM MANAGER", 16, WHITE, True).pack(side="left", padx=(0,22))
        self.buttons = []
        for i, t in enumerate(TABS):
            b = button(self.nav, t, lambda n=i:self.show(n))
            b.pack(side="left", fill="y")
            self.buttons.append(b)
        self.switch = button(self.nav, "", self.toggle)
        self.switch.pack(side="right", padx=18)
        self.status = label(root, "", 14, MUTED)
        self.status.pack(side="bottom", fill="x", padx=30, pady=14)
        self.body = box(root, BG)
        self.body.pack(fill="both", expand=True, padx=30, pady=(22,0))
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.show(0)

    def close(self):
        self.real.close()
        self.sample.close()
        self.root.destroy()

    def toggle(self):
        self.db = self.sample if self.db is self.real else self.real
        self.show(0)

    def show(self, tab, note=""):
        self.tab = tab
        for child in self.body.winfo_children():
            child.destroy()
        for i,b in enumerate(self.buttons):
            b.configure(bg=BG if i==tab else PANEL, fg=WHITE if i==tab else MUTED)
        demo = self.db is self.sample
        self.switch.configure(text="К моей команде →" if demo else "Открыть демо")
        self.status.configure(text=note or ("Демо • Данные сбросятся при закрытии окна" if demo
                                              else "Моя команда • Изменения сохраняются в SQLite"))
        self.names = app.roster(self.db)
        self.active = app.active(self.db)
        self.counts = app.totals(self.db.execute((app.ROOT/"results.sql").read_text("utf8")))
        self.events = self.db.execute("""SELECT s.id,s.opponent,s.starts_at,
            count(g.won),coalesce(sum(g.won),0) FROM series s
            LEFT JOIN game g ON s.id=g.sid GROUP BY s.id ORDER BY s.starts_at DESC,s.id DESC""").fetchall()
        header = box(self.body, BG)
        header.pack(fill="x",pady=(0,20))
        titles = ("Обзор команды","Состав команды","Матчи","Статистика игроков")
        label(header,titles[tab],28,WHITE,True).pack(side="left")
        label(header,"  /  ДЕМО" if demo else "  /  МОЯ КОМАНДА",14,RED,True).pack(side="left",pady=(8,0))
        if tab != 3:
            button(header, "+  Добавить игрока" if tab==1 else "+  Новая встреча",
                   self.add_player if tab==1 else self.new_match,True).pack(side="right")
        if tab==0:
            self.overview()
        elif tab==2:
            self.matches()
        else:
            self.players(tab==1)

    def overview(self):
        cards = box(self.body,BG)
        cards.pack(fill="x")
        n = sum(r[3] for r in self.events)
        w = sum(r[4] for r in self.events)
        for i,(name,value,color) in enumerate([("В составе",len(self.active),WHITE),
                ("Сыграно карт",n,WHITE),("Победы",w,GREEN),("Поражения",n-w,RED),
                ("Доля побед",rate(n,w),WHITE)]):
            cards.columnconfigure(i,weight=1,uniform="card")
            card = box(cards)
            card.grid(row=0,column=i,sticky="ew",padx=(0 if not i else 6,0 if i==4 else 6))
            label(card,name,14,MUTED).pack(anchor="w",padx=16,pady=(14,0))
            label(card,value,30,color,True).pack(anchor="w",padx=16,pady=(2,14))
        line=box(self.body,FIELD)
        line.pack(fill="x",pady=(12,0))
        line.configure(height=6)
        if n:
            box(line,GREEN).place(relwidth=w/n,relheight=1)
            box(line,RED).place(relx=w/n,relwidth=(n-w)/n,relheight=1)
        label(self.body,"Календарь встреч",19,WHITE,True).pack(anchor="w",pady=(22,10))
        if self.events:
            def open_match(event):
                sid=event.widget.identify_row(event.y)
                if sid:
                    self.show(2)
                    self.listing.selection_set(sid)
                    self.listing.see(sid)
                    self.history()
            self.event_table().bind("<Double-1>",open_match)
        else:
            label(self.body,"Добавьте пять игроков в разделе «Состав», затем создайте встречу.",16,MUTED).pack(anchor="w")
            button(self.body,"Перейти к составу",lambda:self.show(1)).pack(anchor="w",pady=16)

    def event_table(self, height=5):
        rows=[(sid,("  "+date[8:10]+"."+date[5:7]+"."+date[:4]+date[10:], rival,
                   f"{w} : {n-w}" if n else "Запланировано", n)) for sid,rival,date,n,w in self.events]
        return table(self.body,{"Дата и время":170,"Соперник":340,"Счёт по картам":150,"Карты":85},rows,height)

    def players(self, edit):
        if edit:
            tools=box(self.body,BG)
            tools.pack(fill="x",pady=(0,12))
            label(tools,"При удалении из состава история карт сохраняется.",14,MUTED).pack(side="left")
            button(tools,"Убрать / вернуть",self.change).pack(side="right")
        rows=[]
        for pid,name in self.names.items():
            n,w=self.counts.get(pid,(0,0))
            rows.append((pid,("  "+name,"В составе" if pid in self.active else "Архив",n,w,n-w,rate(n,w))))
        self.grid=table(self.body,{"Игрок":235,"Статус":135,"Карты":90,"Победы":100,"Поражения":120,"Доля побед":125},rows)

    def change(self):
        if not self.grid.selection():
            return self.status.configure(text="Сначала выберите игрока.")
        pid=self.grid.selection()[0]
        if pid in self.active and not messagebox.askyesno("Состав",f"Убрать {self.names[pid]} из состава? История останется."):
            return
        app.archive(self.db,pid,pid in self.active)
        self.show(1,"Состав обновлён.")

    def matches(self):
        if not self.events:
            label(self.body,"Встреч пока нет. Создайте первую встречу.",16,MUTED).pack(anchor="w")
            return
        self.listing=self.event_table(3)
        row=box(self.body,BG)
        row.pack(fill="x",pady=12)
        self.caption=label(row,"",17,WHITE,True)
        self.caption.pack(side="left")
        button(row,"+  Записать карту",self.new_game).pack(side="right")
        self.bottom=box(self.body)
        self.bottom.pack(fill="both",expand=True)
        self.listing.bind("<<TreeviewSelect>>",self.history)
        first=str(self.events[0][0])
        self.listing.selection_set(first)
        self.history()

    def history(self,event=None):
        if not self.listing.selection():
            return
        self.sid=int(self.listing.selection()[0])
        rival=next(r[1] for r in self.events if r[0]==self.sid)
        self.caption.config(text="Карты   /   "+rival)
        for widget in self.bottom.winfo_children(): widget.destroy()
        rows=[]
        for num,won in self.db.execute("SELECT num,won FROM game WHERE sid=? ORDER BY num",(self.sid,)):
            names=[self.names[p] for p, in self.db.execute(
                "SELECT pid FROM appearance WHERE sid=? AND num=? ORDER BY role",(self.sid,num))]
            rows.append((num,("   "+str(num),"Победа" if won else "Поражение","   /   ".join(names))))
        if rows:
            table(self.bottom,{"Карта":70,"Результат":115,"Игроки по позициям 1–5":600},rows,3)
        else:
            label(self.bottom,"   Сыгранных карт пока нет.",15,MUTED).pack(anchor="w",pady=16)

    def dialog(self,title):
        win=tk.Toplevel(self.root)
        win.title(title)
        win.resizable(False,False)
        win.configure(bg=PANEL)
        win.transient(self.root)
        win.grab_set()
        win.bind("<Escape>",lambda e:win.destroy())
        body=box(win)
        body.pack(padx=24,pady=20)
        label(body,title,21,WHITE,True).pack(anchor="w",pady=(0,14))
        win.geometry(f"+{self.root.winfo_rootx()+200}+{self.root.winfo_rooty()+35}")
        return body

    def save_button(self,body,save,tab):
        error=label(body,"",14,RED)
        error.configure(wraplength=410)
        error.pack(fill="x",pady=4)
        def commit():
            try:
                sid=save()
            except (ValueError,sqlite3.Error) as exc:
                error.configure(text=str(exc))
                return
            body.winfo_toplevel().destroy()
            self.show(tab,"Данные сохранены." if self.db is self.real else "Демо • Изменения внесены до закрытия.")
            if sid:
                self.listing.selection_set(str(sid))
                self.listing.see(str(sid))
                self.history()
        button(body,"Сохранить",commit,True).pack(fill="x")
        body.winfo_toplevel().bind("<Return>",lambda e:commit())

    def add_player(self):
        b=self.dialog("Новый игрок")
        label(b,"Игровой ник",14,MUTED).pack(anchor="w")
        name=entry(b)
        name.configure(width=34)
        name.focus_set()
        self.save_button(b,lambda:app.add(self.db,name.get()),1)

    def new_match(self):
        if len(self.active)<5:
            return self.show(1,"Сначала добавьте не менее пяти активных игроков.")
        b=self.dialog("Новая встреча")
        label(b,"Соперник",14,MUTED).pack(anchor="w")
        rival=entry(b)
        rival.focus_set()
        label(b,"Дата и время   •   ДД.ММ.ГГГГ ЧЧ:ММ",14,MUTED).pack(anchor="w")
        date=entry(b,datetime.now().strftime("%d.%m.%Y %H:%M"))
        label(b,"Заявка с запасными   •   Щелчок меняет выбор",14,MUTED).pack(anchor="w")
        area=box(b)
        area.pack(fill="x",pady=6)
        names=tk.Listbox(area,selectmode="multiple",exportselection=False,height=7,width=38,
            font=("Segoe UI",-16),bg=FIELD,fg=WHITE,selectbackground="#236255",bd=0,highlightthickness=0)
        scroll=ttk.Scrollbar(area,command=names.yview)
        scroll.pack(side="right",fill="y")
        names.config(yscrollcommand=scroll.set)
        names.pack(fill="x",expand=True)
        keys=list(self.active)
        for p in keys: names.insert("end","  "+self.names[p])
        names.selection_set(0,"end")
        def save():
            try: datetime.strptime(date.get(),"%d.%m.%Y %H:%M")
            except ValueError: raise ValueError("Проверьте дату и время встречи.")
            return app.schedule(self.db,rival.get(),date.get(),[keys[i] for i in names.curselection()])
        self.save_button(b,save,2)

    def new_game(self):
        keys=[p for p in self.active if p in app.pool(self.db,self.sid)]
        if len(keys)<5:
            return self.status.config(text="В заявке меньше пяти активных игроков. Верните игрока или создайте новую встречу.")
        b=self.dialog("Запись карты")
        previous=[p for p, in self.db.execute(
            "SELECT pid FROM appearance WHERE sid=? ORDER BY num DESC, role LIMIT 5",(self.sid,))]
        order=[p if p in keys else None for p in previous] or keys[:5]
        spare=iter(p for p in keys if p not in order)
        fields=[]
        for i,role in enumerate(ROLES):
            row=box(b)
            row.pack(fill="x",pady=5)
            label(row,f"{i+1}   {role}",15,MUTED).pack(side="left",padx=(0,20))
            field=ttk.Combobox(row,state="readonly",font=("Segoe UI",-15),width=24,
                               values=[self.names[p] for p in keys])
            field.current(keys.index(order[i] or next(spare)))
            field.pack(side="right",ipady=4)
            fields.append(field)
        label(b,"Результат нашей команды",14,MUTED).pack(anchor="w",pady=(15,5))
        result=ttk.Combobox(b,state="readonly",values=["Поражение","Победа"],font=("Segoe UI",-16))
        result.pack(fill="x",ipady=4)
        def save():
            if result.current()<0: raise ValueError("Укажите результат карты.")
            app.record(self.db,self.sid,[keys[f.current()] for f in fields],result.current())
            return self.sid
        self.save_button(b,save,2)


if __name__=="__main__":
    root=tk.Tk()
    Desktop(root)
    root.mainloop()
