import calendar 
import re
from dotenv import load_dotenv
from openai import (
    OpenAI,
    APIConnectionError,
    RateLimitError,
    APIStatusError
)
from pathlib import Path 

load_dotenv(Path(__file__).parent / ".env", override=True)
client = OpenAI()



#!/usr/bin/env python
# coding: utf-8

# In[ ]:


# In[ ]:


from pathlib import Path



# In[1]:


import sqlite3
from pathlib import Path

db_path = Path(__file__).parent / "expenses.db" 
# print("Database path:",db_path.resolve())
# print("Database exists:", db_path.exists())


# cursor.execute("""
# SELECT name
# FROM sqlite_master 
# WHERE type = 'table'
# """)

# tables = cursor.fetchall()

# print(tables)


# In[3]:


# cursor.execute("SELECT * FROM expenses LIMIT 5")
# rows = cursor.fetchall()

# for row in rows:
#     print(row)


# In[4]:


def get_expenses():
    conn = None

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.execute("SELECT * FROM expenses")
        rows = cursor.fetchall()
        return rows

    except sqlite3.Error as e:
        print("Database error:", e)
        return []
        
    finally:
        if conn is not None:
            conn.close()


# In[5]:


# expenses_data = get_expenses()
# print("Total expenses records:",len(expenses_data))
# print(expenses_data[:3])


# In[6]:


def get_income():
    conn = None
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.execute("SELECT * FROM income")
        rows = cursor.fetchall()
    
        return rows

    except sqlite3.Error as e:
        print("Database error:", e)
        return []
        
    finally:
        if conn is not None:
            conn.close()


# In[7]:


# income_data = get_income()
# print("Total income records:",len(income_data))
# print(income_data[:3])


# In[8]:


# cursor.execute("PRAGMA table_info(budget)")
# print(cursor.fetchall())


# In[9]:


def get_budgets():
    conn = None
    try:
        conn = sqlite3.connect(db_path)
    
        cursor = conn.execute("SELECT * FROM budget")
        
        rows = cursor.fetchall()
    
        return rows

    except sqlite3.Error as e:
        print("Database Error:", e)
        return []
        
    finally:
        if conn is not None:
            conn.close()


# In[10]:


# budget_data = get_budgets()
# print("Total Budget records:",len(budget_data))
# print(budget_data[:3])


# In[11]:


# cursor.execute("PRAGMA table_info(threshold)")
# print(cursor.fetchall())


# In[12]:


def get_threshold():
    conn = None
    try:
        conn = sqlite3.connect(db_path)
   
        cursor = conn.execute("SELECT * FROM threshold")
        rows = cursor.fetchall()
        return rows
     
    except sqlite3.Error as e:
        print("Database error:", e)
        return []
     
    finally:
        if conn is not None:
            conn.close()



# In[13]:


# threshold_data = get_threshold()
# print("Total Threshold records:",len(threshold_data))
# print(threshold_data)


# In[14]:


def get_financial_summary():
    expenses = get_expenses()
    income = get_income()
    expense_amounts = [row[3] for row in expenses]
    income_amounts = [row[1] for row in income]
    total_expense = sum(expense_amounts)
    total_income = sum(income_amounts)
    
    summary = {
        "total_expense_records": len(expenses),
        "total_income_records": len(income),
        "total_expense_amount": total_expense,
        "total_income_amount": total_income
    }
    
    return(summary)
   


# In[15]:


# get_financial_summary()


# # In[16]:


# expenses = get_expenses()
# print(expenses[0][3])


# # In[17]:


# expense_amounts = [row[3] for row in expenses]
# print(expense_amounts)


# # In[18]:


# total_expense = sum(expense_amounts)
# print(total_expense)


# # In[19]:


# income = get_income()
# income_amounts = [row[1] for row in income]
# print(income_amounts)


# # In[20]:


# total_income = sum(income_amounts)
# print(total_income)


# # In[21]:


# summary = get_financial_summary()
# print(summary)
# print(summary["total_income_amount"])
# print(summary["total_expense_amount"])


# # In[22]:


# balance = summary["total_income_amount"]-summary["total_expense_amount"]
# if balance > 0:
#     print("You have a surplus.")
#     print(balance)
# elif balance < 0:
#     print("You have a deficit.")
#     print(balance)
# else:
#     print("Income and Expenses are Equal.")
#     print(balance)


# In[23]:


def financial_insights():
    summary = get_financial_summary()
    balance = summary["total_income_amount"]-summary["total_expense_amount"]
    if balance > 0:
        print("You have a surplus.")

    elif balance < 0:
        print("You have a deficit.")

    else:
        print("Income and Expenses are Equal.")

    return balance


# In[24]:


# result=financial_insights()
# print("Returned balance:", result)


# In[25]:


def highest_spending_category():
    conn = sqlite3.connect(db_path)
    try:
        query = """
        SELECT category,SUM(amount)
        FROM expenses
        GROUP BY category
        ORDER BY SUM(amount) DESC
        LIMIT 1
        """
        cursor = conn.execute(query)
        result = cursor.fetchone()
        if result is None:
            print("No records found.")
        else:
            expensive_category = result[0]
            total_amount = result[1]
            print(f"Your highest spending category is: {expensive_category} \nTotal spent: ₹{total_amount}.")
    finally:
        conn.close()


# In[26]:


# highest_spending_category()


# In[27]:


def category_wise_spending(month, year):
    conn = sqlite3.connect(db_path)
    try:
        query = """
        SELECT category,SUM(amount) AS total_expense
        FROM expenses
        WHERE substr(date,1,4)=?
        AND substr(date,6,2)=?
        GROUP BY category
        ORDER BY total_expense DESC
        """
        cursor = conn.execute(query, (str(year), f"{month:02d}"))
        result = cursor.fetchall()
    
        for category, amount in result:
            print(category,":", amount)

        return result
    except sqlite3.Error as e:
        print("Database error:", e)

    finally:
        conn.close()

# In[28]:


# category_wise_spending()


# In[29]:


def monthly_spending_analysis():
    conn = None
    print("-----Menu--------")
    print("1.Single Month Spending")
    print("2.Compare two month spending")

    try:
        conn = sqlite3.connect(db_path)
        
        choice = int(input("Enter your choice:"))
        if not 0 < choice < 3:
            print("Please enter 1 or 2!")
            return

        if choice == 1:

            month = int(input("Enter month:"))
            if not 0 < month < 13:
                print("Please enter month between 1-12")
                return
            year = int(input("Enter year:"))
            if not 2000 <= year <= 2100:
                print("Please enter year between 2000-2100!")
                return

            query = """
            SELECT SUM(amount)
            FROM expenses
            WHERE substr(date,1,4)=?
            AND substr(date,6,2)=?
            """

            cursor = conn.execute(query,(str(year),f"{month:02d}"))
            result = cursor.fetchone()
            if result[0] is None:
                print("No records found.")
                return
            else:
                print(f"your spending is: ₹{result[0]}")

        elif choice == 2:
            month1 = int(input("Enter first month:"))
            if not 0 < month1 < 13:
                print("Please enter month between 1-12")
                return
            year1 = int(input("Enter year:"))
            if not 2000 <= year1 <= 2100:
                print("Please enter year between 2000-2100!")
                return
            month2 = int(input("Enter 2nd month:"))
            if not 0 < month2 < 13:
                print("Please enter month between 1-12")
                return
            year2 = int(input("Enter year:"))
            if not 2000 <= year2 <= 2100:
                print("Please enter year between 2000-2100!")
                return

            query = """
            SELECT SUM(amount)
            FROM expenses
            WHERE substr(date,1,4)=?
            AND substr(date,6,2)=?
            """

            cursor = conn.execute(query,(str(year1),f"{month1:02d}"))
            result1 = cursor.fetchone()

            if result1[0] is None:
                print("No records found for 1st month.")
                return
            else:
                print(f"your first month spending is: ₹{result1[0]}")

            cursor = conn.execute(query,(str(year2),f"{month2:02d}"))
            result2 = cursor.fetchone()

            if result2[0] is None:
                print("No records found for 2nd month.")
                return
            else:
                print(f"your second month spending is: ₹{result2[0]}")

            if not result1[0] == 0:
                percentage_change = abs((result2[0] - result1[0])/result1[0] * 100) 

            else:
                print("Percentage change cannot be calculated.")
                return

            if result1[0] < result2[0] :

                print("Spending increased by:","₹",(result2[0] - result1[0]))
                print(f"Spending increased by {percentage_change:.2f}%")

            elif result1[0] > result2[0] :

                print("Spending decreased by:","₹",(result1[0] - result2[0]))
                print(f"Spending decreased by {percentage_change:.2f}%")

            else:
                print("No change.")
                return


    except ValueError:
        print("please enter valid month and year!")

    except sqlite3.Error as e:
        print("Database error:", e)

    finally:
        if conn is not None:
            conn.close()


# In[30]:


# if __name__ == "__main__":
#     monthly_spending_analysis()


# In[31]:


from datetime import datetime
def daily_spending_analysis():
    conn = None
    try:
        conn = sqlite3.connect(db_path)
        
        year = int(input("Enter year:"))
        if not 2000 <= year <= 2100:
            print("Please enter year between 2000-2100!")
            return
            
        month = int(input("Enter month:"))
        if not 0 < month < 13 :
            print("Please enter month between 1-12")     
            return
        day = int(input("Enter date:"))
        if not 1 <= day <= 31:
            print("Please enter date between 1-31!")
            return

        date_string = f"{year}-{month:02d}-{date:02d}"
        datetime.strptime(date_string, "%Y-%m-%d")   

        query = """
        SELECT SUM(amount)
        FROM expenses
        WHERE substr(date,1,4)=?
        AND substr(date,6,2)=?
        AND substr(date,9,2)=?
        """
        cursor = conn.execute(query,(str(year),f"{month:02d}",f"{date:02d}"))
        result = cursor.fetchone()[0]

        if result is None:
            print("No records found.")
        else:
            print(f"your spending is ₹{result}.")
    except ValueError:
        print("Please enter valid numbers and valid date.")

    except sqlite3.Error as e:
        print("Database error:", e)

    finally:
        if conn is not None:
            conn.close()



# In[32]:





# In[44]:


def spending_insights(month, year):
    conn = None
    from datetime import datetime
    try:
        conn = sqlite3.connect(db_path)
        query =("""
        SELECT COUNT(*),SUM(amount)
        FROM expenses
        WHERE substr(date,1,4)=?
        AND substr(date,6,2)=?;
        """)

        cursor = conn.execute(query, (str(year), f"{month:02d}"))
        result = cursor.fetchone()
        print("Expense query result:",result)

        category_data = category_wise_spending(month,year)

        query = ("""
        SELECT amount 
        FROM budget
        WHERE year=?
        AND month=?
        """)

        cursor = conn.execute(query,(year,month))
        budget_result = cursor.fetchone()

        if not result[0] or result[1] is None :
            print("No Spending records found!")
            return

        else:
            total_spending_record = result[0]
            print("Total speneding record variable:",total_spending_record)
            total_spending_amount = result[1]
            print("Total Spending Records:",total_spending_record)
            print("Total Spending Amount:",total_spending_amount)

            if budget_result is None:
                print("Budget not set!")
                return

            else:
                budget = budget_result[0]
                if not budget:
                    print("Budget is 0.")
                    return
                else:
                    budget_percent = total_spending_amount/budget * 100
                    print("Your Budget is:",budget)

                    query = ("SELECT percentage FROM threshold")

                    cursor = conn.execute(query)
                    threshold_result = cursor.fetchone()

                    if threshold_result is None:
                        print("Threshold not set!")
                        return
                    else:
                        threshold = threshold_result[0]

                        if threshold > budget_percent:
                            print("Threshold status:Normal")
                        elif threshold == budget_percent:
                            print("Threshold Reached!")
                        elif threshold < budget_percent < 100:
                            print(f"Warning: You have used more than your {threshold}% spending threshold.")
                        elif 100 < budget_percent:
                            print("Threshold status: Overspending...")

                    if budget < total_spending_amount:
                        print("Budget Exceeds by:", total_spending_amount - budget)
                        print("Budget Percent Exceeds by:",budget_percent - 100,"%")
                    elif budget > total_spending_amount:
                        print("Remaining Budget:",budget - total_spending_amount)
                        print("Budget Percent Remains by:",100 - budget_percent,"%")
                    elif budget == total_spending_amount:
                        print("Budget Reached!")
                        print("100% budget Used!")
        prompt = f"""
        You are a personal finance assistant.
        
        Analyse the following monthly financial data:
        
        Year:{year}
        Month:{month}
        Total spending records:{total_spending_record}
        Total spending: ₹{total_spending_amount}
        Monthly budget: ₹{budget}
        Budget used: {budget_percent:.2f}%


        Spending threshold: {threshold}%
        Category-wise spending: {category_data}

        Please provide the following analysis in simple English:

        1. **Highest-spending category:** Identify the category with the highest spending using the provided category data. Include its amount.
        2. **Budget analysis:** State whether the monthly budget was exceeded. If exceeded, calculate the excess amount in rupees and the percentage over budget. If not exceeded, state the remaining budget.
        3. **Threshold analysis:** Calculate the threshold amount in rupees using the monthly budget and threshold percentage. Compare actual spending against this amount and clearly state whether the threshold was crossed.
        4. **Recommendations:** Provide exactly 3 practical, category-specific saving suggestions based on the actual spending data.
        5. **Next-month plan:** Suggest a spending allocation for next month that stays within the monthly budget. Ensure all category allocations add up to no more than the total budget.
        6. **Summary:** End with a short summary of the user's spending behaviour.

        Language: Reply in simple, natural Hinglish (Hindi written in English letters).
        Explain financial terms in easy everyday language.
        Avoid complicated English and technical jargon.
        
        Important rules:
        - Use only the financial data provided below.
        - Do not invent transactions, amounts, or categories.
        - Keep recommendations practical and specific to the user's spending.
        - Show all monetary amounts in INR (₹).
        - If information is missing, clearly mention it.
        - Check all calculations before presenting the results.
            
        """
        try:
            response = client.responses.create(
                model = "gpt-5.5",
                input = prompt
            )
    
            print("\n==== AI SPENDING ANALYSIS ====")
            return response.output_text
        except APIConnectionError:
            return "Internet/API connection failed. Please try again."
        except RateLimitError:
            return "API rate limit or quota issue. Please check your API usage."
        except APIStatusError as e:
            return f"OpenAI API error. Status code: {e.status_code}"

    except ValueError:
        return "Please enter valid values only."

    except sqlite3.Error as e:
        return f"Database error: {e}"

    finally:
        if conn is not None:
            conn.close()

def get_chatbot_data(month, year):
    conn = None
    try:
        conn = sqlite3.connect(db_path)
        query = """
        SELECT COUNT(*), SUM(amount)
        FROM expenses
        WHERE substr(date, 1, 4) = ?
        AND substr(date, 6, 2) = ?
        """
    
        cursor = conn.execute(
            query,
            (str(year),f"{month:02d}")
        )
    
        result = cursor.fetchone()
    
        return result

    except sqlite3.Error as e:
        print("Database error:", e)
        return None

    finally:
        if conn is not None:
            conn.close()

# data = get_chatbot_data(9,2026)
# print("Chatbot Financial Data:", data)

def get_chatbot_category_data(month, year):
    conn = None
    try:
        conn = sqlite3.connect(db_path)
        query = """
        SELECT category, SUM(amount)
        FROM expenses 
        WHERE substr(date, 1, 4) = ?
        AND substr(date, 6, 2) = ?
        GROUP BY category 
        ORDER BY SUM(amount) DESC
        """
    
        cursor = conn.execute(
            query,
            (str(year),f"{month:02d}")
        )
    
        result = cursor.fetchall()
    
        return result

    except sqlite3.Error as e:
        print("Database error:", e)
        return None

    finally:
        if conn is not None:
            conn.close()

# data = get_chatbot_category_data(9,2026)
# print("Chatbot Financial Category Data:",data)

def get_chatbot_budget(month, year):
    conn = None
    try:
        conn = sqlite3.connect(db_path)
        query = """
        SELECT amount 
        FROM budget 
        WHERE year = ?
        AND month = ?
        """
    
        cursor = conn.execute(
            query,
            (year, month)
        )
    
        result = cursor.fetchone()
    
        return result

    except sqlite3.Error as e:
        print("Database error:", e)
        return None

    finally:
        if conn is not None:
            conn.close()
        

# data = get_chatbot_budget(9,2026)
# print("Your Monthly budget is:", data)

def get_chatbot_income(month, year):
    conn = None
    try:
        conn = sqlite3.connect(db_path)

        query = """
        SELECT SUM(amount)
        FROM income
        WHERE substr(date, 1, 4) = ?
        AND substr(date, 6, 2) = ?
        """
    
        cursor = conn.execute(
            query,
            (str(year), f"{month:02d}")
        )
    
        result = cursor.fetchone()
    
        return result
        
    except sqlite3.Error as e:
        print("Database error:", e)
        return None

    finally:
        if conn is not None:
            conn.close()

# data = get_chatbot_income(9,2026)
# print("Your Monthly Income is:", data)

def get_chatbot_financial_context(month, year):
    financial_data = {
        "total_expenses": get_chatbot_data(month, year),
        "category_wise_spending": get_chatbot_category_data(month, year),
        "monthly_budget": get_chatbot_budget(month, year),
        "monthly_income":get_chatbot_income(month, year)
    }
    
    return financial_data

# data = get_chatbot_financial_context(9, 2026)
# print(data)

def extract_month_year(user_question, default_month, default_year):
    #Identify month and year from user question

    months = [name.lower() for name in calendar.month_name if name]

    month_number = default_month
    
    for month in months:
        if month in user_question.lower():
            month_number = list(calendar.month_name).index(month.title())

            print("Month number:", month_number)

    year_match = re.search(r'\b(20\d{2})\b', user_question)

    if year_match:
        year = int(year_match.group(1))

    else:
        year = default_year

    print("Year:", year)
    return month_number, year

def financial_chatbot(user_question, month, year):
    try:

        month, year = extract_month_year(user_question, month, year)

        financial_data = get_chatbot_financial_context(month, year)

        prompt = f"""
        You are a Personal Financial Assistant.
    
    
        User Question:
        {user_question}
    
        Financial Year: {year}
        Financial Month: {month}
    
        User Financial Data:
        {financial_data}
    
        Instructions:
        1. Answer the user's question using the provided financial data.
        2. Give accurate calculations.
        3. Explain answers simple Hinglish.
        4. Do not invent transactions or financial amounts.
        5. If information is unavailable, clearly mention it.
        6. Give practical financial suggestions whenever relevant.
        """
        
        response = client.responses.create(
           model = "gpt-5.5",
           input = prompt
        )

        return response.output_text

    except APIConnectionError:
        return "Internet/API connection failed. Please try again."

    except RateLimitError:
        return "API rate limit or quota issue. Please check your API usage."

    except APIStatusError as e:
        return f"OpenAI API error. Status code: {e.status_code}"

    except Exception as e:
        return f"Unexpected error: {e}"

# test = financial_chatbot("How much did I spend this month?", 9, 2026)
# print(test)
    
# In[45]:


# if __name__ == "__main__":
    # spending_insights()


# In[ ]:


# query = ("SELECT percentage FROM threshold")

# cursor = conn.execute(query)
# threshold_result = cursor.fetchone()

# if threshold_result is None:
#     print("Threshold not set!")
# else:
#     threshold = threshold_result[0]
#     print(threshold)


# # In[ ]:


# cursor = conn.execute("""SELECT name
# FROM sqlite_master
# WHERE type = 'table'
# """
# )
# print(cursor.fetchall())


# # In[ ]:


# cursor = conn.execute("""
# SELECT *
# FROM budget""")
# print(cursor.fetchall())


# In[ ]:





# In[ ]:




