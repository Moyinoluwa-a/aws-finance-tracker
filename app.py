from flask import Flask, render_template, request, jsonify
import pymysql
import os
from datetime import datetime

app = Flask(__name__)

# Database connection
def get_db():
    return pymysql.connect(
        host=os.getenv('DB_HOST'),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASSWORD'),
        database=os.getenv('DB_NAME'),
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor
    )

# Initialize DB table
def init_db():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INT AUTO_INCREMENT PRIMARY KEY,
            category VARCHAR(50),
            amount DECIMAL(10,2),
            description VARCHAR(255),
            date_created TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    cursor.close()
    conn.close()

@app.route('/', methods=['GET'])
def index():
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Finance Tracker</title>
        <style>
            body { font-family: Arial; margin: 20px; }
            form { border: 1px solid #ccc; padding: 20px; width: 400px; }
            input, select { width: 100%; padding: 10px; margin: 10px 0; box-sizing: border-box; }
            button { width: 100%; padding: 10px; background: #4CAF50; color: white; border: none; cursor: pointer; }
            .expenses { margin-top: 30px; }
            table { width: 100%; border-collapse: collapse; }
            th, td { border: 1px solid #ddd; padding: 10px; text-align: left; }
            th { background: #4CAF50; color: white; }
        </style>
    </head>
    <body>
        <h1>Personal Finance Tracker</h1>
        <form id="expenseForm">
            <h2>Add Expense</h2>
            <label>Category:</label>
            <select id="category" required>
                <option>Food</option>
                <option>Transport</option>
                <option>Entertainment</option>
                <option>Utilities</option>
                <option>Other</option>
            </select>
            <label>Amount ($):</label>
            <input type="number" id="amount" step="0.01" required>
            <label>Description:</label>
            <input type="text" id="description" placeholder="Optional">
            <button type="submit">Add Expense</button>
        </form>

        <div class="expenses">
            <h2>Recent Expenses</h2>
            <table id="expensesTable">
                <thead>
                    <tr>
                        <th>Category</th>
                        <th>Amount</th>
                        <th>Description</th>
                        <th>Date</th>
                    </tr>
                </thead>
                <tbody id="expensesBody"></tbody>
            </table>
            <h3>Total: $<span id="total">0.00</span></h3>
        </div>

        <script>
            async function loadExpenses() {
                const response = await fetch('/api/expenses');
                const expenses = await response.json();
                let total = 0;
                document.getElementById('expensesBody').innerHTML = expenses.map(e => {
                    total += parseFloat(e.amount);
                    return '<tr><td>' + e.category + '</td><td>$' + parseFloat(e.amount).toFixed(2) + '</td><td>' + e.description + '</td><td>' + new Date(e.date_created).toLocaleDateString() + '</td></tr>';
                }).join('');
                document.getElementById('total').textContent = total.toFixed(2);
            }

            document.getElementById('expenseForm').addEventListener('submit', async (e) => {
                e.preventDefault();
                const expense = {
                    category: document.getElementById('category').value,
                    amount: document.getElementById('amount').value,
                    description: document.getElementById('description').value
                };
                await fetch('/api/expenses', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(expense)
                });
                document.getElementById('expenseForm').reset();
                loadExpenses();
            });

            loadExpenses();
        </script>
    </body>
    </html>
    '''

@app.route('/api/expenses', methods=['GET'])
def get_expenses():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM expenses ORDER BY date_created DESC')
    expenses = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(expenses)

@app.route('/api/expenses', methods=['POST'])
def add_expense():
    data = request.json
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO expenses (category, amount, description) VALUES (%s, %s, %s)',
        (data['category'], data['amount'], data['description'])
    )
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({'status': 'success'}), 201

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy'}), 200

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000)
