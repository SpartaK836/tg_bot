from config import TOKEN
import telebot
from telebot.types import Message, ReplyKeyboardMarkup as rkm, ReplyKeyboardRemove as rkr, InlineKeyboardMarkup as ikm,\
    InlineKeyboardButton as ikb, CallbackQuery
import time

from db import write_user

bot = telebot.TeleBot(TOKEN)
del_reply = rkr()
users = {}

def delay(seconds: int | float):
    time.sleep(seconds)


@bot.message_handler(commands=['start'])
def start(m: Message):
    bot.send_message(m.chat.id, text='Привет, я - Бот', reply_markup=del_reply)


@bot.message_handler(commands=['help'])
def help_1(m: Message):
    kb = rkm(True, True)
    kb.row('привет', 'Мне нужна помощь с ботом')
    kb.row('как у тебя дела?', 'тоже хорошо')
    kb.row('как погода?')
    bot.send_message(m.chat.id, text='Чем могу помочь?', reply_markup=kb)


@bot.message_handler(commands=['dialogue'])
def dialogue(m: Message):
    bot.send_message(m.chat.id, text='Привет, как тебя зовут?')
    bot.register_next_step_handler(m, dialogue2)



def dialogue2(m: Message):
    users[m.chat.id] = {"name": m.text}
    bot.send_message(m.chat.id, text=f'Привет, {users[m.chat.id]["name"]}')
    delay(3)
    bot.send_message(m.chat.id, text='Сколько тебе лет?')
    bot.register_next_step_handler(m, dialogue3)

def dialogue3(m: Message):
    users[m.chat.id]['age'] = m.text
    kb = rkm(True, True)
    kb.row('Да', 'Нет')
    bot.send_message(m.chat.id, text=f'Классный возраст!\n\nПодтверди данные:\nИмя: {users[m.chat.id]["name"]}\n'
                                     f'Возраст: {users[m.chat.id]["age"]}\nВсё верно?', reply_markup=kb)
    bot.register_next_step_handler(m, dialogue4, kb)

def dialogue4(m: Message, kb: rkm):
    if m.text == 'Да':
        try_to_write = write_user([m.chat.id, users[m.chat.id]["name"], users[m.chat.id]["age"], 'Владивосток'])
        if try_to_write:
            bot.send_message(m.chat.id, text='Отлично, регистрация завершена', reply_markup=del_reply)
        else:
             bot.send_message(m.chat.id, text='Ты уже зарегистрирован', reply_markup=del_reply)
    elif m.text == 'Нет':
        bot.send_message(m.chat.id, text='Давай тогда подкорректируем', reply_markup=del_reply)
    else:
        bot.send_message(m.chat.id, text='Тебе необходимо воспользоваться клавиатурой', reply_markup=kb)
        bot.register_next_step_handler(m, dialogue4, kb)



@bot.message_handler(commands=['inline'])
def inline(m: Message):
    kb = ikm()
    kb.row(ikb(text='google', url='google.com'))
    kb.row(ikb(text='yandex', url='yandex.ru'), ikb(text='github', url='github.com'))
    kb.row(ikb(text='wiki', url='wiki.ru'))
    kb.row(ikb(text='Действие 1', callback_data='action1'))
    kb.row(ikb(text='Действие 2', callback_data='action2'))
    kb.row(ikb(text='Действие 3', callback_data='action3'))
    bot.send_message(m.chat.id, text='Выбери кнопку', reply_markup=kb)


@bot.callback_query_handler(func=lambda call: True)
def callback(c: CallbackQuery):
    print(c.data)
    if c.data == 'action1':
        bot.answer_callback_query(c.id, text='Всплывающее уведомление', show_alert=True)
        bot.send_message(c.message.chat.id, text='Ты нажал на кнопку действие 1')
    elif c.data == 'action2':
        bot.edit_message_reply_markup(c.message.chat.id, c.message.message_id, reply_markup=None)
        bot.send_message(c.message.chat.id, text='Я кнопка, которая удаляет инлайн клавиатуру')
    elif c.data == 'action3':
        kb = ikm()
        kb.row(ikb(text='Подтвердить', callback_data='accept'))
        bot.edit_message_text('Вы действительно хотите подтвердить действие?', c.message.chat.id,
                              c.message.message_id, reply_markup=kb)
    elif c.data == 'accept':
        bot.edit_message_reply_markup(c.message.chat.id, c.message.message_id, reply_markup=None)
        bot.send_message(c.message.chat.id, text='Действие подтверждено')





@bot.message_handler(content_types=['text'])
def text_handler(m: Message):
    msg = m.text.lower()
    if msg == 'привет':
        bot.reply_to(m, 'привет, как дела?')
    elif msg == 'хорошо':
        bot.send_message(m.chat.id, f'{m.from_user.full_name}, отлично!')
    elif msg == 'как у тебя дела?':
        bot.reply_to(m, 'всё хорошо, у тебя как?', reply_markup=del_reply)
    elif msg == 'тоже хорошо':
        bot.reply_to(m, 'понял тебя, как чувствуешь себя?', reply_markup=del_reply)
    elif msg == 'как погода?':
        bot.reply_to(m, 'хорошая')
    elif msg == 'нормально':
        bot.reply_to(m, 'хорошо')
    elif 'дурак' in msg:
        bot.send_message(m.chat.id, 'Не обзывайся')
        bot.delete_message(m.chat.id, m.message_id)
    elif msg == 'мне нужна помощь с ботом':
        bot.reply_to(m, 'что именно помочь с ботом?')

    else:
        bot.send_message(m.chat.id, text='Неизвестный текст')
        print(m.chat.id, f'https://t.me/{m.from_user.username}')


@bot.message_handler(content_types=['audio'])
def audio_handler(m: Message):
    audio1 = m.audio
    time_aud = f'{audio1.duration // 60} min {audio1.duration % 60} sec'
    txt = (f'{audio1.performer} - {audio1.title}\n'
           f'{time_aud}\n'
           f'{round(audio1.file_size / 1024**2, 2)}mb')
    print(txt)
    bot.send_message(m.chat.id, txt)
    audio_id = audio1.file_id
    audio_info = bot.get_file(audio_id)
    audio_download = bot.download_file(audio_info.file_path)
    print(audio_id, audio_info, audio_download)
    with open(f'sounds/{audio1.file_unique_id}.mp3', 'wb') as f:
        f.write(audio_download)
    print('audio сохранено')


@bot.message_handler(content_types=['photo'])
def photo_handler(m: Message):
    photo1 = m.photo[-1]
    print(photo1)
    photo_id = photo1.file_id
    photo_info = bot.get_file(photo_id)
    photo_download = bot.download_file(photo_info.file_path)
    with open(f'images/{photo1.file_unique_id}.jpg', 'wb') as f:
        f.write(photo_download)
    print('photo сохранено')


bot.infinity_polling()
