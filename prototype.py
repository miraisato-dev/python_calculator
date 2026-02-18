class Memory:
    def __init__(self):
        self.__value = 0

    def save(self, value):
        self.__value = value

    def load(self):
        return self.__value

    def clear(self):
        self.__value = 0
    
class Operation: # Opeationクラスの定義(Operationは計算して返すのみ)
    # Operationは部品なので状態保持をしないほうがいい, totalはCalculatorクラスに持たせる
    # ステートレス（状態を持たない設計）のため__init__（コンストラクタ）は不必要だが、
    # 設定情報は持って大丈夫
    
    def __init__(self):
        # dictionaryにする
        self.__operations = {
            '+': lambda total, num: total + num, # lambda関数(無名関数) いちいち関数名を付けることなくキーに関数を登録できる
            '-': lambda total, num: total - num,
            '*': lambda total, num: total * num,
            '/': self.__safe_divide,
            '%': self.__remain_divide,
            '**': lambda total, num: total ** num
        }

    def __safe_divide(self, total, num):
        if num == 0:
            raise ValueError('Cannot divide by zero')
        return total / num
    
    def __remain_divide(self, total, num):
        if num == 0:
            raise ValueError('Cannot divide by zero')
        return total % num

    def calculate(self, total, op, num):
        if op not in self.__operations:
            raise ValueError('Invalid operator')
        return self.__operations[op](total, num) # key指定

class Calculator: # Calculatorクラスの定義
    def __init__(self, initial=0, operation=None): # コンストラクタで属性の定義と初期化
        # 属性の定義=「このクラスはこんな属性を持っている」
        # 属性の初期化=「そのクラスが持っている属性に最初の値を設定する作業」
        self.__total = initial
        self.__memory = Memory() # composition (Calculator has a Memory/ without Memory, it no longer be a Calculator)
        # Calculatorの中にMemoryオブジェクトを作って持たせている=Memoryクラスを基に self.__memory というインスタンスを作る
        self.__operation = operation if operation else Operation() # composition (Calculator has a Operation, without Operation, it no longer be a Calculator)
        self.__history = [] # undo用リスト

    def calculate(self, op, num):
        self.__history.append(self.__total) # 計算結果をappend calculateの実行前に保存しておく必要
        self.__total = self.__operation.calculate(self.__total, op, num)
        
        if isinstance(self.__total, float) and self.__total.is_integer():
            self.__total = int(self.__total)
        
        return self.__total
    
    def memory_save(self):
        self.__memory.save(self.__total)

    def memory_load(self):
        self.__total = self.__memory.load()
        return self.__total
    
    def memory_clear(self):
        self.__memory.clear() # 自分で定義したclearメソッド 値を0にする

    def undo(self):
        if self.__history:
            self.__total = self.__history.pop() # リストの最後尾をはじく／削除
        return self.__total
    
    def clear_all(self): # 計算結果をリセット(0)してメモリだけそのまま
        self.__total = 0
        self.__history.clear() # リストの全要素を削除 コレクションに付随する組み込みメソッドclear()


    # composition　「あるクラスが、別のクラスを“部品として内部に持つ”設計」
    # ないとダメな参照 会社がないなら社長は存在しない
    # aggregation 持ってるけど別になくても生きていける参照 社員が自分のパソコンを登録する


# CLI 入力ループ 実際に計算を入力していく

initial = float(input("Enter: initial number"))
calc = Calculator(initial) # Calculatorクラスを基にしてcalcというインスタンス変数を生成する

while True:
    user_input = input("Enter: expression(ex. + 10) or exit or memo or load")

    if user_input == 'exit':
        break

    if user_input == 'memo':
        calc.memory_save()
        print('Saved to memory')
        continue

    if user_input == 'load':
        result = calc.memory_load()
        print("Loaded from memory:", result)
        continue

    if user_input == 'clear':
        calc.memory_clear()
        print("Memory cleared")
        continue

    if user_input == 'undo':
        result = calc.undo()
        print('Undo:', result)
        continue

    try: # エラーが起きるかもしれない処理
        op, num = user_input.split()
        num = float(num)

        result = calc.calculate(op, num)
        print("Result:", result)

    except Exception as e: # エラーが起きたときの処理
        print("Error:", e) # Exceptionはエラーの型、eは実際に発生したエラーの中身
