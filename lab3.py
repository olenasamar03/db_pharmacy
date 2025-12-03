import tokenize_uk as tok
import pymorphy3
import sqlite3
from sqlite3 import Error


class Word:
    s_morph = pymorphy3.MorphAnalyzer(lang='uk')
    def __init__(self, form, lemma, pos, freq):
        self._form = form
        self._lemma = lemma
        self._pos = pos
        self._freq = freq

    @staticmethod
    def from_token(token, freq):
        parsed = Word.s_morph.parse(token)[0]
        return Word(token, parsed.normal_form, parsed.tag.POS, freq)

    def show(self):
        print(f"Словоформа : {self._form}             Лема : {self._lemma}             Частина мови : {self._pos}              Частота : {self._freq}")

    def to_tuple(self):
        return (self._form, self._lemma, self._pos, self._freq)

class Sample:
    def __init__(self, text):
        self._text = text
        self._tokens = tok.tokenize_words(self._text)
        self._words_list = [s.lower() for s in self._tokens if s[0].isalpha()]

    def get_words(self):
        words_set = set()
        words = []
        for word_str in self._words_list:
            if word_str in words_set:
                continue

            words_set.add(word_str)
            freq = self._words_list.count(word_str)
            words.append(Word.from_token(word_str, freq))

        return words

    def show(self, words):
        for word in words:
            word.show()

class SQL:
    def __init__(self, db_file):
        self._connection = SQL.create_connection(db_file)
        self._cursor = self._connection.cursor()

    @staticmethod
    def create_connection(db_file):
        conn = None
        try:
            conn = sqlite3.connect(db_file)
            print(f"SQLite version: {sqlite3.version}")
        except Error as e:
            print(e)

        return conn

    def create_word_freq_table(self):
        create_word_freq = '''
        CREATE TABLE IF NOT EXISTS WordFreq (
            word_id INTEGER PRIMARY KEY AUTOINCREMENT,
            form TEXT,
            lemma TEXT,
            pos TEXT,
            freq INTEGER
        );
        '''

        self._cursor.execute(create_word_freq)
        self._connection.commit()

    def insert_into_freq_table(self, word):
        data_tuple = word.to_tuple()
        result = '''
        INSERT INTO WordFreq (form, lemma, pos, freq)
        VALUES(?, ?, ?, ?);
        '''
        self._cursor.execute(result, data_tuple)
        self._connection.commit()

    def generate_word_freq_table(self, words):
        self.create_word_freq_table()

        for word in words:
            self.insert_into_freq_table(word)

    def select_pos_freq(self):
        result = '''
        SELECT
            pos,
            COUNT(word_id) as count
        FROM
            WordFreq
        GROUP BY
            pos
        ORDER BY
            count DESC
        '''
        rows = self._cursor.execute(result)
        print("\nЧастини мови та їх частота:")
        print("-" * 40)
        for row in rows:
            print(f"Частина мови: {row[0]:<10} Кількість: {row[1]}")

    def close(self):
        if self._connection:
            self._connection.close()


if __name__ == "__main__":
    sql = SQL('data/freq.db')
    
    # Розкоментуйте, щоб створити та наповнити таблицю
    # with open("data/text.txt", encoding="utf-8", mode="r") as f:
    #     text = f.read()
    #     smpl = Sample(text)
    #     words = smpl.get_words()
    #     sql.generate_word_freq_table(words)
    
    sql.select_pos_freq()
    sql.close()

 