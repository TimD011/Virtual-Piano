from tkinter import * #Рисование холстов и клавиш
from PIL import Image, ImageTk #Использование иконок в окнах прорграммы
import os #Поиск файлов в той же папке, в которой находится программа
import sys #Специальный атрибут Pyinstaller 
import pygame #Интеграция звуков
pygame.mixer.init() #Микшер
#Присутствует умножение сантиметров на 36, т.к. в одном сантиметре 36 пикселей

"""Настройки размеров (в сантиметрах)"""
WHITE_WIDTH_CM = 2.0 #Ширина белой клавиши
WHITE_HEIGHT_CM = 14.5 #Высота белой клавиши
BLACK_WIDTH_CM = 1.0 #Ширина чёрной клавиши
BLACK_HEIGHT_CM = 8.5 ##Высота чёрной клавиши

"""Цветовые настройки"""
COLOR_WHITE_DEFAULT = "white"
COLOR_WHITE_PRESSED = "orange"
COLOR_BLACK_DEFAULT = "black"
COLOR_BLACK_PRESSED = "#703911"
COLOR_OUTLINE_BUTTON = "gray"

"""Настройки размеров холстa и боковой панели"""
root = Tk() #Создание холста
root.title("Piano") #Название холста
root.resizable(width = False, height = False) #Условие неизменяемости холста

control_panel = Frame(root, bg="black", width=150, height=522) #Панель справа
control_panel.pack(side=RIGHT, fill=Y) #Перенос панели на правую сторону окна
control_panel.pack_propagate(False) #Фиксирует размер панели (150x522), игнорируя размеры кнопок

"""Создание холста"""
canvas = Canvas(root, width=int(WHITE_WIDTH_CM * 8 * 36), #Фиксированная ширина (восемь белых клавиш по 2 см)
                 height=int(WHITE_HEIGHT_CM * 36), #Фиксированная высота (высота белой клавиши)
                 bg="white", #Белый задний фон
                 highlightthickness=0) #highlightthickness - холст не создаёт отступов вокруг себя
canvas.pack(side=LEFT) #Без expand=True и fill=BOTH — холст не растягивается 

"""Иконка окна"""
try:
    if getattr(sys, 'frozen', False): #Проверяет, «заморожена» ли программа (Если файл запущен как скрипт .py то обозначает как False. Если как .exe ,то True)
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(__file__)
    icon_path = os.path.join(base_path, "images", "piano.ico")  #Полный путь к файлу 
    img = Image.open(icon_path) #Открываем файл через Pillow
    icon = ImageTk.PhotoImage(img) #Преобразуем в формат Tkinter
    root.iconphoto(False, icon) #Устанавливаем иконку
except Exception as e:
    print(f"Ошибка: {e}")
    print("Иконка не загружена, но программа продолжит работу.") #Сообщение пользователю об ошибке
root["bg"] = "#FFF" #Устанавливает белый цвет фона для главного окна root.

"""Клавиши пианино, их звуки и привязка к кнопкам клавиатуры компьютера"""
key_to_button = {} #Словарь, устанавливает связь между клавишами клавиатуры компьютера и клавишами пианино.
sounds_dir = os.path.join(os.path.dirname(__file__), "..", "sounds") #Путь к папке со звуками (sounds)
sounds = {} #Пустой словарь, в котором хранятся загруженные звуки для каждой ноты.
notes = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B", "C2"] #Список всех нот, которые будут использоваться в программе (12 стандартных + верхняя C2).

# Если программа запущена как .exe, используем временную папку PyInstaller, иначе обычную папку
if getattr(sys, 'frozen', False):
    base_path = sys._MEIPASS
else:
    base_path = os.path.dirname(__file__)

sounds_dir = os.path.join(base_path, "sounds") #3агружает звуковой файл и сохраняет его в словарь sounds под ключом note
for note in notes:
    try:
        file_path = os.path.join(base_path, "sounds", f"note_{note}.wav") #Cоздаёт путь к файлу
        sounds[note] = pygame.mixer.Sound(file_path)  #3агружает звуковой файл и сохраняет его в словарь sounds под ключом note
    except:
        print(f"Звук для ноты {note} не найден")  #Если файл не найден или повреждён, программа не вылетает, а выводит сообщение в консоль
"""Функции взаимодействия с клавишами компьютера"""
def on_key_press(event): # Функция нажатия клавиши
    key = event.keysym.lower()
    if key in key_to_button: #Проверяет, есть ли в словаре key_to_button запись для нажатой клавиши. Если её нет (например клавиша z), то программа ничего не делает
        btn = key_to_button[key] #Если клавиша найдена, она извлекает из словаря соответствующую кнопку Button и присваивает её переменной btn
        # Меняем оранжевый на цвет, совпадающий с activebackground |  Визуальное нажатие - смена цвета клавиши
        if hasattr(btn, "note") and btn.note in ["C#", "D#", "F#", "G#", "A#"]: #Проверка, является ли клавиша чёрной
            btn.configure(bg = COLOR_BLACK_PRESSED)  # Цвет для изменения чёрных клавиш
        else:
            btn.configure(bg = COLOR_WHITE_PRESSED)   # Цвет для изменения белых клавиш
        
        if hasattr(btn, "note"): #Проверяет, есть ли у кнопки атрибут note (то есть привязана ли к ней нота)
            note = btn.note #Получает имя ноты (например, "C", "C#").
            if note in sounds and not btn.is_playing: #Проверка, загружен ли звук для этой ноты в словарь sounds И не играет ли уже звук (not btn.is_playing).
                sounds[note].play() #Воспроизведение звука, если он не игает
                btn.is_playing = True #Предотвращение повторного воспроизведения той же ноты, пока она ещё звучит.

def on_key_release(event): # Функция отпускания клавиши
    key = event.keysym.lower() #Получение символа нажатой клавиши (например, 'A', 'S', 'W') и перевод его в нижний регистр (W → w)
    if key in key_to_button: #Проверка, есть ли такая клавиша в словаре key_to_button, и получение соответствующей кнопки.
        btn = key_to_button[key]
        if btn.cget("bg") in [COLOR_WHITE_PRESSED, COLOR_BLACK_PRESSED]:  # Проверяем, что клавиша была нажата
            # Определяем, чёрная это клавиша или белая
            if hasattr(btn, "note") and btn.note in ["C#", "D#", "F#", "G#", "A#"]:
                btn.configure(bg = COLOR_BLACK_DEFAULT)  # Чёрные клавиши возвращаются в чёрный
            else:
                btn.configure(bg = COLOR_WHITE_DEFAULT)  # Белые клавиши возвращаются в белый
            
            if hasattr(btn, "note"): # Останавливаем звук и сбрасываем флаг
                note = btn.note
                if note in sounds:
                    sounds[note].stop()
                    btn.is_playing = False

"""Кнопки на панеле справа"""
def show_help(): # Кнопка "Справка"
    help_window = Toplevel(root) #Создаёт окно со справкой
    help_window.title("Справка - Как играть | Help - How to play") #Текст кнопки
    help_window.geometry("540x576") #Фиксированный размер окна 
    help_window.resizable(width=False, height=False) #Окно становится неизменяемым
    help_window.attributes('-toolwindow', True) #Убирает кнопку "Развернуть" 

    # Текст справки
    help_text = """PLEASE SELECT THE ENGLISH KEYBOARD LAYOUT
ПОЖАЛУЙСТА, ВКЛЮЧИТЕ АНГЛИЙСКУЮ РАСКЛАДКУ

English:

Piano keys and the corresponding keys on the keyboard:
(The first letter is capitalised, the second is lowercase)

White keys:                                 
C (do) →  A (a)
D (re) →  S (s)
E (mi) →  D (d)
F (fa) →  F (f)
G (sol) →  G (g)
A (la) →  H (h)
B (si) →  J (j)
C2 (do in the second octave) →  K(k)

Black keys:
C# (do sharp) →  W (w)
D# (re sharp) →  E (e)
F# (fa sharp) →  T (t)
G# (sol sharp) →  Y (y)
A# (la sharp) →  U (u)
--------------------------------------------------------------
Russian(Русский):

Клавиши пианино и соответствующие клавиши клавиатуры:
(первая буква - латиница, вторая - кириллица)                                                          
                                                                        
Белые клавиши:                                 
C (до) →  A (Ф)
D (ре) →  S (Ы)
E (ми) →  D (В)
F (фа) →  F (А)
G (соль) →  G (П)
A (ля) →  H (Р)
B (си)→  J (О)
C2 (до второй октавы) →  K(Л)

Чёрные клавиши:
C# (до диез)→  W (Ц)
D# (ре диез) →  E (У)
F# (фа диез) →  T (Е)
G# (соль диез) →  Y (Н)
A# (ля диез) →  U (Г)
"""

    text_widget = Text(help_window, wrap=WORD, font=("Consolas", 11)) #Создание: 1) Виджет Text для отображения многострочного текста 2) wrap=WORD - перенос текста по словам (без разрыва) 3) font=("Consolas", 11) - шрифт и его размер
    text_widget.insert(END, help_text) #Вставка содержимого переменной help_text в текстовое поле
    text_widget.pack(fill=BOTH, expand=True, padx=10, pady=10) #Размещает текстовое поле внутри окна справки, чтобы оно занимало всё доступное пространство c отступами в 10 пикселей по краям (padx, pady)
    
    text_widget.config(state="disabled") #Делает текст неизменяемым
    close_help = Button(help_window, text="Закрыть | Close", command=help_window.destroy) #Создание кнопки с текстом (text) и функцией закрытия окна(command)
    close_help.pack(pady=5) #дДобавление 5 пикселей отступа сверху и снизу от кнопки до других элементов (или краёв окна).

help_button = Button(control_panel, #Параметры кнопки справки
                    text="Справка\nHelp", #Текст
                    bg="gray", #Цвет заднего фона
                    fg="white", #Цвет текста
                    font=("Arial", 10, "bold"), #Шрифт, размер и параметр (bold - жирный текст)
                    width=20, #Ширина кноки
                    height=3, #Высота кнопки
                    wraplength=120, #Максимальная ширина текста в пикселях
                    command=show_help) #Команда, выполняемая при нажатии кнопки
help_button.pack(pady=20, padx=10) #Добавление кнопки отступов 

close_button = Button(control_panel, #Параметры кнопки закрытия
                    text="Закрыть\nClose", #Текст
                    bg="red", #Цвет заднего фона
                    fg="white", #Цвет текста
                    font=("Arial", 10, "bold"),  #Шрифт, размер и параметр (bold - жирный текст)
                    width=15, #Ширина кноки
                    height=2, #Высота кнопки
                    command=root.destroy) #Команда, выполняемая при нажатии кнопки
close_button.pack(pady=10) #Добавление кнопки отступов 

"""Функции построения клавиш"""
def draw_white_key(canvas, x_cm, y_cm): #Объявляние функции, принимает холст и координаты левого верхнего угла в сантиметрах (x_cm, y_cm).
    #Рисует белую клавишу с заданными размерами
    x = int(x_cm * 36) #Переводит горизонтальную координату из сантиметров в пиксели, умножая на 36. int() отбрасывает дробную часть.
    y = int(y_cm * 36) #Переводит вертикальную координату
    w = int(WHITE_WIDTH_CM * 36)
    h = int(WHITE_HEIGHT_CM* 36)
    rect = canvas.create_rectangle(x, y, #Координаты левого верхнего угла прямоугольника (в пикселях)
                        x + w, #Координаты правого нижнего угла (ширина w, высота h)
                        y + h, 
                        fill = COLOR_WHITE_DEFAULT, #Заливка цветом — белая клавиша
                        outline = COLOR_OUTLINE_BUTTON, #Цвет обводки
                        width=2) #Толщина обводки — 2 пикселя
    return rect

def draw_black_key(canvas, x_cm, y_cm):
    x = int(x_cm * 36) #Переводит координату x в пиксели
    y = int(y_cm * 36) #Kоордината y в пикселях
    w = int(BLACK_WIDTH_CM * 36) #Ширина w в пикселях
    h = int(BLACK_HEIGHT_CM * 36)#Высота h в пикселях
    rect = canvas.create_rectangle(x, y, x + w, y + h, #Рисует прямоугольник 
                                 fill = COLOR_BLACK_DEFAULT, #C чёрной заливкой
                                 outline = COLOR_OUTLINE_BUTTON, #и серой обводкой 
                                 width=2 #Tолщиной 2 пикселя.
                                 )
    return rect

# Белые клавиши
white_keys_x = [] #Пустой список, который будет хранить координаты X (в сантиметрах) левого верхнего угла каждой белой клавиши.
white_notes = ["C", "D", "E", "F", "G", "A", "B", "C2"]  # Используется для присвоения кнопкам имён нот (btn.note = white_notes[i])
white_keys_mapping = ["a", "s", "d", "f", "g", "h", "j", "k"]  # Используется для связывания клавиш компьютера с кнопками (key_to_button[key] = btn)

__x = 0 #Начальные координаты для размещения первой белой клавиши.
__y = 0 

for i in range(8): #Построение 8 белых клавиш
    btn = Button(root,
                bg = COLOR_WHITE_DEFAULT, #Цвет клавиши - белый
                activebackground = COLOR_WHITE_PRESSED ) #При нажатии - оранжевый
    btn.original_color = COLOR_WHITE_DEFAULT #Основной цвет (нужен для возващения цвета после нажатия)
    btn.is_playing = False #Флаг, чтобы звук не повторялся при удержании
    canvas.create_window(__x, __y, anchor=NW, window=btn, width=72, height=522) #Размещает кнопку на холсте в позиции (__x, __y
    __x += 72 #Смещение кнопки
    key = white_keys_mapping[i] #Извлекает символ клавиши из списка white_keys_mapping по текущему индексу i и сохраняет его в переменную key
    key_to_button[key] = btn #Связывает клавишу клавиатуры с кнопкой
    btn.note = white_notes[i] #Присваивает кнопке имя ноты
# Чёрные клавиши
black_notes = ["C#", "D#", "F#", "G#", "A#"] #Список чёрных нот
black_buttons = [] #Пустой список, который будет хранить координаты X (в сантиметрах) левого верхнего угла каждой чёрной клавиши.
black_keys_mapping = ["w", "e", "t", "y", "u"]  
black_x_positions = [1.5, 3.5, 7.5, 9.5, 11.5] #Координаты X (в сантиметрах) для каждой чёрной клавиши.

for i in range(5):  #Рисование 5 чёрных клавиш
    x_cm = black_x_positions[i] #Взятие координаты X для текущей чёрной клавиши из списка black_x_positions.
    draw_black_key(canvas, x_cm, 0) #Рисует чёрный прямоугольник на холсте
    
    btn = Button( #Создаёт кнопку с чёрным фоном и коричневым цветом при нажатии
        root,
        bg= COLOR_BLACK_DEFAULT, #C чёрным фоном
        activebackground = COLOR_BLACK_PRESSED, #И коричневым цветом при нажатии
        relief="flat",
        borderwidth=0
    )
    btn.original_color = COLOR_BLACK_DEFAULT #Исходный цвет
    btn.is_playing = False #Предотвращения повторного звука
    black_buttons.append(btn) #Связывает клавишу клавиатуры с кнопкой
    
    canvas.create_window(
        x_cm * 36, 0, anchor=NW, window=btn, width=36, height=306 #Чёрная клавиша. Координата X в пикселях, координата Y (0), привязка к северо-западному углу (anchor), виджет — кнопка btn (window), ширина и высота кнопки в пикселях
    )
    
    key = black_keys_mapping[i] #Взятие из списка black_keys_mapping символ клавиши для текущей чёрной клавиши
    key_to_button[key] = btn #Связывает эту клавишу с созданной кнопкой (btn)
    btn.note = black_notes[i] #Присваивает кнопке имя ноты

"""Привязка событий клавиатуры"""
root.bind("<KeyPress>", on_key_press) #При нажатии любой клавиши на клавиатуре вызывается функция on_key_press
root.bind("<KeyRelease>", on_key_release) #При отпускании любой клавиши вызывается функция on_key_release


root.mainloop() #Бесконечный цикл обработки событий (event loop)
