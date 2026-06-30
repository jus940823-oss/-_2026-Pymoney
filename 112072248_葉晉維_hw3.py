# 新增功能是 edit 跟引進 datetime
import sys
from datetime import datetime 
class Record:
    """代表紀錄"""

    def __init__(self, category, description, amount, date = None):
        """建構紀錄"""
        self._category = category
        self._description = description
        self._amount = amount
        if date is None:
            self._date = datetime.now()#使用現在時間
        else:
            self._date = date #否則就用傳進來的時間

    @property
    def category(self):
        """Return category(不用括號)"""
        return self._category

    @property
    def description(self):
        """Return description."""
        return self._description

    @property
    def amount(self):
        """Return amount."""
        return self._amount
    
    @property
    def date(self):
        """Return date."""
        return self._date
    
class Categories:
    """建立 category 的多層清單及提供 category 相關的 methods"""

    def __init__(self):
        """建立 category 的多層清單"""
        self._categories = [
            'expense',
            [
                'food',
                ['meal', 'snack', 'drink'],
                'transportation',
                ['bus', 'railway']
            ],
            'income',
            ['salary', 'bonus']
        ]

    def view(self, categories=None, level=0):
        """第0層不縮排,第1層縮排4格,第2層縮排8格,以此類推"""
        if categories is None: # 第一次在主程式呼叫是沒給參數的
            categories = self._categories # 叫出多層清單

        for category in categories:
            if type(category) == list:
                self.view(category, level + 1)# 如果是清單的話就透過遞迴進入下一層，level + 1  
            else:# 如果不是清單，就代表找到底了 # Base class
                print(f'{" " * 4 * level}- {category}')

    def is_category_valid(self, category, categories = None):
        """確認該種類是否存在"""
        if categories is None: # 第一次在主程式呼叫是沒給 categories 的, ex：category = "meal", categories = None
            categories = self._categories # 叫出多層清單
        if type(categories) == list: 
            for child in categories:
                if self.is_category_valid(category, child):
                    return True
            return False

        return category == categories # 第一次是 "meal" != "expense"，回傳 False，繼續 for 往後面找

    def find_subcategories(self, category):
        def find_subcategories_gen(category, categories, found = False): #第一個參數是要找的種類，第二個是目前正在搜尋的節點，第三個是是否已經找到目標分類
            if type(categories) == list: #如果要搜尋的節點是清單 Recursive Case
                for index, child in enumerate(categories):
                    yield from find_subcategories_gen(category, child, found) #把子遞迴產生的所有結果直接往上丟，yeild from 可以直接接一個 generator
                    if (child == category and index + 1 < len(categories) and type(categories[index + 1]) == list): # 子分類 list 一定放在下一個位置
                        yield from find_subcategories_gen(category, categories[index + 1], True)
            else: # base case
                if categories == category or found:
                    yield categories
        return list(find_subcategories_gen(category, self._categories))# 把 generator 產生的東西全部收集成 list, 類似於 flatten
    
class Records:
    """維護 records 及 initial money 以及主程式的 function"""

    def __init__(self):
        """類似於之前的初始化"""
        self._records = []
        try:
            with open('records.txt', "r") as fh:
                if len(fh.readline()) == 0:#是空檔案或第一行讀不到 money
                    raise ValueError
                else:#是正常的，但已經讀了第一行，需要回到第一行給下面讀 money
                    fh.seek(0)#重置
                try:
                    self._money = int(fh.readline())
                    for line in fh.readlines():
                        date_str, cat, desc, amt = line.strip().split()
                        amt = int(amt)
                        date = datetime.strptime(date_str,"%Y-%m-%d")
                        self._records.append(Record( cat, desc, amt, date))
                    
                except ValueError:#這裡 catch 第13行 try: 的內容產生的 ValueError，也就是第一行無法轉成 integer
                    print("Invalid format in records.txt. Deleting the contents.")
                    self._records = []
                    try:
                        self._money = int(input("How much money do you have? "))#請用戶輸入 money 並轉為整數
                    except ValueError:
                        print("Invalid value for money. Set to 0 by default.")
                        self._money = 0
                else:#有成功換成 integer 才 print Welcome back！
                    print("Welcome back!")
        except FileNotFoundError:#當檔案不存在，轉而讓使用者輸入金額
            try:
                self._money = int(input("How much money do you have? "))#請用戶輸入 money 並轉為整數
            except ValueError:
                print("Invalid value for money. Set to 0 by default.")
                self._money = 0
        except ValueError:#這裡catch第 10 行 raise 的 ValueError，也就是空檔案或第一行讀不到 money 的問題
            print("Invalid format in records.txt. Deleting the contents.")
            self._records = []
            try:
                self._money = int(input("How much money do you have? "))#請用戶輸入 money 並轉為整數
            except ValueError:
                print("Invalid value for money. Set to 0 by default.")
                self._money = 0

    def view(self):
        """秀紀錄跟餘額給使用者"""
        print("Here's your expense and income records:")
        print(f'{"Date":<12} {"Category":<15} {"Description":<20} Amount')#這裡只要印出字串，不需要使用變數
        print('=============== ==================== ======')

        for record in self._records:
            print(f'{record.date:%Y-%m-%d} {record.category:<15} {record.description:<20} {record.amount}') #這裡的 self 是 record

        print('===========================================')
        balance = self._money
        for record in self._records:
            balance += record.amount #因為前面用了property，所以可以這樣用
        print(f'Now you have {balance} dollars.')

    def add(self, record_input, categories):
        """讓使用者加入紀錄"""
        items = record_input.split(',')#用 split 將 input 拆成 list
        add_records = []#建立一個暫存變數
        for item in items:
            try:
                record = item.strip().split()
                assert len(record) == 3
                cat, desc, amt = record
                amt = int(amt)
                if not categories.is_category_valid(cat):
                    print('The specified category is not in the category list.')
                    print('You can check the category list by command "view categories".')
                    print('Fail to add a record.')
                    return None #讓程式在這裡結束，且不要回傳任何值
                else:
                    add_records.append(Record(cat, desc, amt))
            except AssertionError: #當 len(record) != 3 時觸發
                print("The format of a record should be like this: meal breakfast -50.") 
                print("Fail to add a record.")
                return None
            except ValueError:
                print("Invalid value for money. ")
                print("Fail to add a record. ")
                return None
        self._records.extend(add_records)#去修改 Class Records 的 self._records

    def delete(self):
        """讓使用者刪除紀錄，為避免同一個紀錄輸入兩次導致選擇刪除的對象有問題，解決方法為讓使用者輸入該紀錄的 index"""
        for i, record in enumerate(self._records):
            print(f"{i}: {record.date:%Y-%m-%d} {record.category} {record.description} {record.amount}")# ex: 以 0: breakfast -50 的形式表達並提供給使用者挑選 index
        delete_record = input("Which record do you want to delete? ")
        try:
            target = int(delete_record) #主程式已經問過一次，裡面不用再問
        except ValueError:
            print("Invalid format. Fail to delete a record.")
            return None
        if 0 <= target < len(self._records):#確定index不會超出範圍
            self._records.pop(target)#用 pop 刪掉
        else:#處理超出範圍的 index
            print("There's no record with this index you offer. Fail to delete a record.")

    def save(self):
        """把紀錄存在檔案裡"""
        with open("records.txt", "w") as fh:
            fh.write(f"{self._money}\n")
            list_of_texts = []
            for record in self._records:
                text = (f"{record.date:%Y-%m-%d} {record.category} {record.description} {record.amount}\n")
                list_of_texts.append(text)
            fh.writelines(list_of_texts)
    
    def find(self, category, target_categories):
        """找出 category 還有 subcategories 的紀錄"""
        filtered_records = list(filter(lambda record : record.category in target_categories , self._records)) #target_categories 是 find_categories 回傳的清單
        #找出 record.category 中有在 target_categories 的紀錄
        print(f'Here\'s your expense and income records under category "{category}":')
        print(f'{"Date":<12} {"Category":<15} {"Description":<20} Amount')#這裡不是變數
        print('=============== ==================== ======')
        total_amount = 0
        for record in filtered_records:
            print(f'{record.date:%Y-%m-%d} {record.category:<15} {record.description:<20} {record.amount}')
            total_amount += record.amount

        print('===========================================')
        print(f'The total amount above is {total_amount}.')

    def edit(self, categories):#新增功能
        """讓使用者可以直接編輯紀錄，不用像原本要先 delete 和 add"""
        for i, record in enumerate(self._records):
            print(f"{i}: {record.date:%Y-%m-%d} {record.category} {record.description} {record.amount}")# ex: 以 0: breakfast -50 的形式表達並提供給使用者挑選 index
        try:
            edit_target = int(input("Which record do you want to edit? Please enter index: "))
            edited_cat, edited_desc, edited_amt = input("Enter new category, description and new amount: ").split()
            edited_amt = int(edited_amt)
        except ValueError:
            print("Invalid format. Fail to edit a record.")
            return None
        if not categories.is_category_valid(edited_cat): #判斷是否是合法種類
            print('The specified category is not in the category list.')
            print('You can check the category list by command "view categories".')
            print('Fail to edit a record.')
            return None
        
        if 0 <= edit_target < len(self._records):
            self._records[edit_target] = Record(edited_cat, edited_desc, edited_amt)
        else:
            print("There's no record with this index you offer. Fail to edit a record.")
        return None

categories = Categories()
records = Records()

#主程式
while True:
    command = input('\nWhat do you want to do (add / view / delete / view categories / find / edit / exit)? ')
    if command == 'add':
        record = input('Add some expense or income records with category, description, and amount (separate by spaces):\ncat1 desc1 amt1, cat2 desc2 amt2, cat3 desc3 amt3, ...\n')
        records.add(record, categories)
    elif command == 'view':
        records.view()
    elif command == 'delete':
        records.delete()
    elif command == 'view categories':
        categories.view()
    elif command == 'find':
        category = input('Which category do you want to find? ')
        target_categories = categories.find_subcategories(category)
        records.find(category, target_categories)#為了符合check point 9 中的輸出格式，必須要傳入category
    elif command == 'edit':
        records.edit(categories)
    elif command == 'exit':
        records.save()
        break
    else:
        sys.stderr.write('Invalid command. Try again.\n')
