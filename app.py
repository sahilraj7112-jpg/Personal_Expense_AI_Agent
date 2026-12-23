import streamlit as st
import sqlite3
import plotly.express as px
import pandas as pd
from pathlib import Path
from datetime import date

from ai_agent import spending_insights, financial_chatbot

#Page Configuration 
st.set_page_config(
    page_title = "Personal Expense Tracker",
    page_icon = "💰",
    layout = "wide"
)

#Database Connection 
DB_PATH = Path(__file__).parent / "expenses.db"
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
     CREATE TABLE IF NOT EXISTS income (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            date TEXT NOT NULL,
            source TEXT NOT NULL
        )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item TEXT NOT NULL,
    category TEXT NOT NULL,
    amount REAL NOT NULL,
    date TEXT NOT NULL
    )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS budget (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            month INTEGER NOT NULL,
            year INTEGER NOT NULL,
            amount REAL NOT NULL
        )
    """)

    conn.commit()
    conn.close()
init_db()
def get_financial_summary():

    conn = None

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COALESCE(SUM(amount), 0) FROM income")
        total_income = cursor.fetchone()[0]

        cursor.execute("SELECT COALESCE(SUM(amount), 0) FROM expenses")
        total_expense = cursor.fetchone()[0]

        balance = total_income - total_expense

        current_month = date.today().strftime("%Y-%m")

        cursor.execute("""
        SELECT COALESCE (SUM(amount), 0)
        FROM expenses
        WHERE substr(date, 1, 7)=?
        """, (current_month,))

        monthly_spending = cursor.fetchone()[0]

        return {
            "total_income": total_income,
            "total_expense": total_expense,
            "balance": balance,
            "monthly_spending": monthly_spending
        }

    finally:
        if conn is not None:
            conn.close()

def get_category_expenses():
    conn = None
    
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

    
        cursor.execute("""
            SELECT category, SUM(amount)
            FROM expenses
            GROUP BY category
            ORDER BY SUM(amount) DESC
        """)

        category_data = cursor.fetchall()
        
        return category_data 

    except sqlite3.Error as e:
        st.error(f"Database Error: {e}")
        return []

    finally:
        if conn is not None:
            conn.close()

def get_expense_records():
    conn = None
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        df = pd.read_sql_query("""
            SELECT *
            FROM expenses
            ORDER BY date DESC
        """, conn)

        return df

    except sqlite3.Error as e:
        st.error(f"Database Error: {e}")
        return pd.DataFrame()

    finally:
        if conn is not None:
            conn.close()

def get_income_records():

    conn = None

    try:
        conn = sqlite3.connect(DB_PATH)
        
        df = pd.read_sql_query("""
            SELECT id, amount, date, source
            FROM income
            ORDER BY date DESC
        """, conn)

        return df

    except sqlite3.Error as e:
        st.error(f"Database Error: {e}")
        return pd.DataFrame()

    finally:
        if conn is not None:
            conn.close()
        
    
def get_monthly_comparison():
    conn = None
    
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT substr(date, 1, 7) AS month,
                   SUM(amount)
            FROM expenses
            GROUP BY month
            ORDER  BY month
        """)

        monthly_data = cursor.fetchall()

        cursor.execute("""
            SELECT substr(date, 1, 7) AS month,
                   SUM(amount)
            FROM  income
            GROUP BY month
            ORDER BY month
        """)

        income_data = cursor.fetchall()

        return monthly_data, income_data

    except sqlite3.Error as e:
        st.error(f"Database Error: {e}")
        return [], []

    finally:
        if conn is not None:
            conn.close()

def get_monthly_budget():

    conn = None

    try:

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
    
        today = date.today()
    
        
        cursor.execute("""
        SELECT amount
        FROM budget
        WHERE month = ? AND year = ?
        ORDER BY id DESC
        LIMIT 1
        """, (today.month, today.year))

        result = cursor.fetchone()

        return result[0] if result else 0 

    except sqlite3.Error as e:
        st.error(f"Database Error: {e}")
        return 0

    finally:
        if conn is not None:
            conn.close()

        
#Application Header
st.title("💰 Personal Expense Tracker")

st.subheader("AI Powered Financial Management System")

st.write("Manage your income,expenses and financial health.")

#sidebar Navigation 
st.sidebar.title("Navigation")

menu = st.sidebar.selectbox(
    "Select Page",
    [
        "Dashboard",
        "Add Expense",
        "Add Income",
        "Income Analytics",
        "Expense Analytics",
        "Budget Management",
        "AI Financial Assistant"
    ]
)

#Dashboard
if menu == "Dashboard":
    st.header("📊 Financial Dashboard")

    try:
        data = get_financial_summary()

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Total Income",
                "₹" + str(round(float(data["total_income"]), 2))
            )

        with col2:
            st.metric(
                "Total Expenses",
                "₹" + str(round(float(data["total_expense"]), 2))
            )

        with col3:
            st.metric(
                "Current Balance",
                "₹" + str(round(float(data["balance"]), 2))
            )

        with col4:
            st.metric(
                "Monthly Spending",
                "₹" + str(round(float(data["monthly_spending"]), 2))
            )

        st.success("Database connected successfully!")

        #Category-wise Expense Chart
        st.subheader("📊 Category-wise Expense Analysis")

        category_data = get_category_expenses()

        if category_data:

            categories = [row[0] for row in category_data]
            amounts = [row[1] for row in category_data]

            fig = px.pie(
                names=categories,
                values=amounts,
                hole=0.4,
                title="Expenses by Category"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:
            st.info("No expense records available.")


        #Monthly Income vs Expense Chart
        st.subheader("📈 Monthly Income vs Expense")

        expense_data, income_data = get_monthly_comparison()

        expense_df = pd.DataFrame(
            expense_data,
            columns=["Month","Expenses"]
        )

        income_df = pd.DataFrame(
            income_data,
            columns=["Month","Income"]
        )

        monthly_df = pd.merge(
            expense_df,
            income_df,
            on="Month",
            how="outer"
        ).fillna(0)

        if not monthly_df.empty:

            fig = px.bar(
                monthly_df,
                x="Month",
                y=["Income","Expenses"],
                barmode="group",
                title="Monthly Financial Comparison",
                labels={
                    "value": "Amount (₹)",
                    "variable": "Financial Type"
                }
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )
        else:
            st.info("No monthly financial data available.")


        #Monthly Budget Progress 
        st.subheader("🎯 Monthly Budget Progress")

        monthly_budget = get_monthly_budget()
        monthly_spending = data["monthly_spending"]

        if monthly_budget > 0:

            spending_percentage = (
                monthly_spending / monthly_budget
            ) * 100

            st.write(
                f"Monthly Budget: ₹{monthly_budget}"
            )

            st.write(
                f"Monthly Spending: ₹{monthly_spending}"
            )

            st.progress(
                min(spending_percentage / 100, 1.0)
            )

            st.write(
                f"Budget Used: {spending_percentage:.2f}%"
            )

            if spending_percentage >= 100:
                st.error("⚠️ Monthly budget exceeded!")

            elif spending_percentage >= 80:
                st.warning("⚠️ You are approching your budget limit!")

            else:
                st.success("Your spending is within budget.")

        else:
            st.info(
                "No budget set for the current month."
            )
            
    except Exception as e:
        st.error(f"Database Error: {e}")

elif menu == "Add Expense":

    st.header("➕ Add New Expense")

    with st.form("expense_form"):

        item = st.text_input("Expense Item")

        category = st.selectbox(
            "Select Category",
            [
                "Food",
                "Grocery",
                "Electronics",
                "Furniture",
                "Transport",
                "Shopping",
                "Other"
            ]
        )

        amount = st.number_input(
            "Enter Amount (₹)",
            min_value = 0.0,
            step = 100.0
        )

        expense_data = st.date_input(
            "Expense Date",
            value = date.today()
        )

        submit = st.form_submit_button(
            "Save Expense"
        )

        if submit:
            if not item.strip():
                st.warning("Please enter expense item.")

            elif amount <= 0:
                st.warning("Please enter a valid amount.")

            else:
                conn = None

                try:
                    conn = sqlite3.connect(DB_PATH)
                    
                    conn.execute("""
                        INSERT INTO expenses
                        (item,category,amount,date)
                        VALUES(?,?,?,?)
                    """,(
                        item.strip(),
                        category,
                        amount,
                        expense_data.isoformat()
                    ))

                    conn.commit()

                    st.success("Expense added successfully!")

                except sqlite3.Error as e:
                    st.error(f"Database Error:{e}")

                finally:
                    if conn is not None:
                        conn.close()

elif menu == "Add Income":

    st.header("💰 Add New Income")

    with st.form("income_form"):

        source = st.text_input("Income Source")

        amount = st.number_input(
        "Enter Income Amount(₹)",
        min_value=0.0,
        step=500.0
        )

        income_date = st.date_input(
            "Income Date",
            value=date.today()
        )

        submit = st.form_submit_button(
            "Save Income"
        )

        if submit:

            if not source.strip():
                st.warning("Please enter income source.")

            elif amount <= 0:
                st.warning("Please enter a valid amount.")

            else:
                conn = None

                try:
                    conn = sqlite3.connect(DB_PATH)
                    
                    conn.execute("""
                        INSERT INTO income
                        (amount,date,source)
                        VALUES(?,?,?)
                    """, (
                        amount,
                        income_date.isoformat(),
                        source.strip()
                    ))

                    conn.commit()

                    st.success("Income added successfully!")

                except sqlite3.Error as e:
                    st.error(f"Database Error: {e}")

                finally:
                    if conn is not None:
                        conn.close()


elif menu == "Income Analytics":

    st.header("💰 Income Analytics")
    try:
        df = get_income_records()
    
        if not df.empty:
    
            #1. Total Income Records
            st.metric(
                "Total Income Records",
                len(df)
            )
            
            #2. Total Income Amount
    
            st.metric(
                "Total Income",
                f"₹{df['amount'].sum():,.2f}"
            )
            
            #3. Category-wise-Income
            st.subheader("Category-wise Income")
    
            category_df = (
                df.groupby("source")["amount"]
                .sum()
                .reset_index()
            )
    
            fig = px.pie(
                category_df,
                names = "source",
                values = "amount",
                hole = 0.4,
                title = "Income Distribution"
            )
    
            st.plotly_chart(
                fig,
                use_container_width=True
            )
    
    
            st.success("Income records loaded successfully!")
    
            #4. Monthly Income Analysis
            st.subheader("Monthly Income Analysis")
    
            df["Month"] = pd.to_datetime(
                df["date"]
            ).dt.strftime("%Y-%m")
    
            monthly_df = (
                df.groupby("Month")["amount"]
                .sum()
                .reset_index()
            )
    
            fig = px.bar(
                monthly_df,
                x="Month",
                y="amount",
                title="Monthly Incomes Trend",
                labels={
                    "Month": "Month",
                    "amount": "Income Amount (₹)"
                },
                text_auto = True
             )
    
            fig.update_xaxes(
                type="category",
                tickangle = 0
            )
    
            st.plotly_chart(
                fig,
                use_container_width=True
            )
    
            #5. Highest Income
            st.subheader("Highest Income")
    
            highest = df.loc[df["amount"].idxmax()]
    
            st.metric(
                "Highest Income",
                f"₹{highest['amount']:,.2f}"    
            )
    
            st.write("Source:", highest["source"])
    
            #6. All Income Records
            st.subheader("All Income Records")
    
            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )
    
        else:
            st.info("No Income records available.")
            
    except Exception as e:
        st.error(f"Income Analytics Error: {e}")
        
elif menu == "Expense Analytics":

        st.header("📊 Expense Analytics")
        try:
            df = get_expense_records()
    
            if not df.empty:
    
                #1. Total Expense Records
                st.metric(
                    "Total Expense Records",
                    len(df)
                )
    
                #2. Category-wise-Expense
                st.subheader("Category-wise Expense")
    
                category_df = (
                    df.groupby("category")["amount"]
                    .sum()
                    .reset_index()
                )
    
                fig = px.pie(
                    category_df,
                    names = "category",
                    values = "amount",
                    hole = 0.4,
                    title = "Expense Distribution"
                )
    
                st.plotly_chart(
                    fig,
                    use_container_width=True
                )
    
                #3. Monthly Expense Analysis
                st.subheader("Monthly Expense Analysis")
    
                df["Month"] = pd.to_datetime(
                    df["date"]
                ).dt.strftime("%Y-%m")
    
                monthly_df = (
                    df.groupby("Month")["amount"]
                    .sum()
                    .reset_index()
                )
    
                fig = px.bar(
                    monthly_df,
                    x="Month",
                    y="amount",
                    title="Monthly Expenses",
                    labels={"amount": "Expense Amount (₹)"}
                )
    
                st.plotly_chart(
                    fig,
                    use_container_width=True
                )
    
                #4. Highest Expense
                st.subheader("Highest Expense")
    
                highest = df.loc[df["amount"].idxmax()]
    
                st.metric(
                    "Highest Expense",
                    f"₹{highest['amount']:,.2f}"    
                )
    
                st.write("Item:", highest["item"])
                st.write("Category:", highest["category"])
    
                #5. All Expense Records
                st.subheader("All Expense Records")
    
                st.dataframe(
                    df,
                    use_container_width=True,
                    hide_index=True
                )
    
            else:
                st.info("No Expense records available.")
                
        except Exception as e:
            st.error(f"Expense Analytics Error: {e}")

elif menu == "Budget Management":

    st.header("🎯 Budget Management")

    st.subheader("Set Monthly Budget")

    with st.form("budget_form"):

        col1, col2 = st.columns(2)

        with  col1:
            budget_month = st.number_input(
                "Month",
                min_value=1,
                max_value=12,
                value=date.today().month
            )

        with col2:
            budget_year = st.number_input(
                "Year",
                min_value=2000,
                max_value=2100,
                value = date.today().year
            )

        budget_amount = st.number_input(
            "Monthly Budget (₹)",
            min_value=0.0,
            step=1000.0
        )
          
        submit_budget = st.form_submit_button(
            "Save Budget"
        )

        if submit_budget:

            if budget_amount <= 0:
                st.warning("Please enter a valid budget amount.")

            else:
                conn= None

                try:
                    conn = sqlite3.connect(DB_PATH)
                    
                    existing = conn.execute("""
                        SELECT id
                        FROM budget
                        WHERE month =? AND year = ?
                    """, (
                        int(budget_month),
                        int(budget_year)
                    )).fetchone()

                    if existing:
                        conn.execute("""
                            UPDATE budget
                            SET amount =?
                            WHERE id =?
                        """, (
                            budget_amount,
                            existing[0]
                        ))

                    else:
                        conn.execute("""
                            INSERT INTO budget
                            (month, year, amount)
                            VALUES (?,?,?)
                        """, (
                            int(budget_month),
                            int(budget_year),
                            budget_amount
                        ))

                    conn.commit()
                    st.success("Budget saved successfully!")

                except sqlite3.Error as e:
                    st.error(f"Database Error: {e}")

                finally:
                    if conn is not None:
                        conn.close()

                        
elif menu == "AI Financial Assistant":
    
    st.header("🤖 AI Financial Assistant")

    st.write(
        "Get intelligent insights and recommendations "
        "based on your monthly spending."
    )

    col1, col2 = st.columns(2)

    with col1:
        selected_month = st.selectbox(
            "Select Month",
            range(1,13),
            index=date.today().month -1
        )

    with col2:
        selected_year = st.selectbox(
            "Select Year",
            range(2024, date.today().year + 1),
            index=date.today().year -2024
        )

    if st.button("Generate AI Spending Analysis"):

        with st.spinner("AI is analyzing your expenses..."):

            result = spending_insights(
                selected_month,
                selected_year
            )

            if result:
                st.subheader("📊 AI Spending Analysis")
                st.write(result)

            else:
                st.warning("Unable to generate AI analysis.")

    #--------------------------------------------
    #AI Financial Chatbot
    #--------------------------------------------

    st.divider()

    st.subheader("💬 Financial Chatbot")

    st.write("Ask anything about your income, expenses and budget.")

    #Initialize chat history

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    if st.button("🗑️ Clear Chat"):
        st.session_state.chat_history = []
        st.rerun()

    #Display previous messages
    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):
            st.write(message["content"])

    #chat input 
    user_question = st.chat_input(
        "Ask about your finances...."
    )

    if user_question:

        #Save user message
        st.session_state.chat_history.append({
            "role": "user",
            "content": user_question
        })

        with st.chat_message("user"):
            st.write(user_question)

        #Generate AI response
        with st.chat_message("assistant"):

            with st.spinner("AI is thinking...."):

                response = financial_chatbot(
                    user_question,
                    selected_month,
                    selected_year
                )

            st.write(response)

        #Save AI response
        st.session_state.chat_history.append({
            "role": "assistant",
            "content": response
        })



        
