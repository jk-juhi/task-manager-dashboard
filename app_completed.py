#task manager

from flask import Flask, render_template_string, request, redirect, url_for
import collections

app = Flask(__name__)

# --- DATA STRUCTURES BACKEND ---
class Task:
    def __init__(self, task_id, title, priority):
        self.task_id = int(task_id)
        self.title = title
        self.priority = int(priority)  # 1 = High, 2 = Medium, 3 = Low

    def __repr__(self):
        return f"[ID: {self.task_id}] {self.title} (Priority: {self.priority})"


# Global instances of our data structures
task_array = []                        # 1. ARRAY
incoming_queue = collections.deque()   # 2. QUEUE
undo_stack = []                        # 3. STACK
search_result = None                   # Temporary storage for search output


# --- HTTP FLASK ROUTES ---

@app.route('/')
def index():
    """Renders the main dashboard showing all data structures."""
    global search_result
    res = search_result
    search_result = None  # Clear search after displaying once

    return render_template_string(HTML_TEMPLATE,
                                  queue=list(incoming_queue),
                                  array=task_array,
                                  stack=undo_stack,
                                  search_result=res)


@app.route('/enqueue', methods=['POST'])
def enqueue():
    """Adds a task to the incoming QUEUE."""
    task_id = request.form.get('task_id')
    title = request.form.get('title')
    priority = request.form.get('priority')

    if task_id and title and priority:
        # Create a new Task object using the user input
        new_task = Task(task_id, title, priority)

        # Enqueue the task at the rear of the queue (FIFO)
        incoming_queue.append(new_task)

    return redirect(url_for('index'))


@app.route('/dequeue')
def dequeue():
    """Removes the oldest task from the incoming queue and stores it in the master array."""

    # Check whether the queue contains any tasks
    if incoming_queue:
        # Remove the task from the front of the queue (FIFO)
        task = incoming_queue.popleft()

        # Store the processed task in the master array
        task_array.append(task)

    return redirect(url_for('index'))


@app.route('/sort')
def sort_tasks():
    """Sorts the task array using Bubble Sort based on task priority."""

    n = len(task_array)

    # Perform Bubble Sort
    for i in range(n):
        # Compare adjacent elements
        for j in range(0, n - i - 1):
            # Swap if the current task has a lower priority ranking
            if task_array[j].priority > task_array[j + 1].priority:
                task_array[j], task_array[j + 1] = task_array[j + 1], task_array[j]

    return redirect(url_for('index'))


@app.route('/search', methods=['POST'])
def search_task():
    """Uses BINARY SEARCH to find a task by ID in the ARRAY."""
    global search_result
    target_id = request.form.get('search_id')

    if not target_id or not task_array:
        search_result = "Not Found (or Array is empty)"
        return redirect(url_for('index'))

    target_id = int(target_id)

    # Binary Search requires the array to be sorted by Task ID
    task_array.sort(key=lambda x: x.task_id)

    # Initialize search boundaries
    left = 0
    right = len(task_array) - 1

    # Perform Binary Search
    while left <= right:
        mid = (left + right) // 2

        if task_array[mid].task_id == target_id:
            search_result = f"FOUND: {task_array[mid]}"
            break
        elif task_array[mid].task_id < target_id:
            left = mid + 1
        else:
            right = mid - 1
    else:
        search_result = f"Task ID {target_id} not found."

    return redirect(url_for('index'))


@app.route('/delete/<int:task_id>')
def delete_task(task_id):
    """Deletes a task from the master array and stores it in the undo stack."""

    # Traverse the array to find the matching Task ID
    for task in task_array:
        if task.task_id == task_id:
            # Remove the task from the array
            task_array.remove(task)

            # Push the deleted task onto the stack (LIFO)
            undo_stack.append(task)
            break

    return redirect(url_for('index'))


@app.route('/undo')
def undo_deletion():
    """Restores the most recently deleted task using the Undo Stack."""

    # Check whether there are deleted tasks available
    if undo_stack:
        # Pop the most recently deleted task (LIFO)
        task = undo_stack.pop()

        # Restore the task to the master array
        task_array.append(task)

    return redirect(url_for('index'))


# --- FRONT-END HTML UI (Embedded String) ---
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Data Structures Dashboard</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 30px; background-color: #f4f6f9; color: #333; }
        h1 { color: #2c3e50; }
        .container { display: flex; gap: 20px; flex-wrap: wrap; margin-bottom: 20px; }
        .card { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); flex: 1; min-width: 280px; }
        .btn { background: #3498db; color: white; padding: 8px 12px; border: none; border-radius: 4px; cursor: pointer; text-decoration: none; display: inline-block; }
        .btn:hover { background: #2980b9; }
        .btn-danger { background: #e74c3c; }
        .btn-danger:hover { background: #c0392b; }
        .btn-success { background: #2ecc71; }
        .btn-success:hover { background: #27ae60; }
        ul { list-style-type: none; padding: 0; }
        li { background: #f8f9fa; margin: 5px 0; padding: 10px; border-left: 5px solid #3498db; display: flex; justify-content: space-between; align-items: center; }
        .search-box { background: #e8f4f8; padding: 15px; border-radius: 8px; margin-bottom: 20px; }
    </style>
</head>
<body>

    <h1>🧠 Task Manager: Data Structures Dashboard</h1>
    <p>Interact with the HTTP client to watch Arrays, Queues, Stacks, Searching, and Sorting work in real-time.</p>

    <div class="card" style="margin-bottom: 20px;">
        <h3>📥 Step 1: Add Task to Incoming Queue</h3>
        <form action="/enqueue" method="POST" style="display: flex; gap: 10px; flex-wrap: wrap;">
            <input type="number" name="task_id" placeholder="Task ID (e.g. 101)" required style="padding: 8px;">
            <input type="text" name="title" placeholder="Task Title" required style="padding: 8px; flex-grow: 1;">
            <select name="priority" style="padding: 8px;">
                <option value="1">Priority 1 (High)</option>
                <option value="2">Priority 2 (Medium)</option>
                <option value="3">Priority 3 (Low)</option>
            </select>
            <button type="submit" class="btn">Enqueue Task</button>
        </form>
    </div>

    <div class="search-box">
        <h3>🔍 Search & 🔀 Sort Operations</h3>
        <form action="/search" method="POST" style="display: inline-block; margin-right: 20px;">
            <input type="number" name="search_id" placeholder="Search by ID" required style="padding: 8px;">
            <button type="submit" class="btn">Binary Search</button>
        </form>
        <a href="/sort" class="btn btn-success">Bubble Sort Array by Priority</a>
        <a href="/undo" class="btn btn-danger" style="float: right;">⏪ Undo Last Delete (Stack Pop)</a>

        {% if search_result %}
            <p style="margin-top: 10px; font-weight: bold; color: #2c3e50;">ℹ️ Search Result: {{ search_result }}</p>
        {% endif %}
    </div>

    <div class="container">

        <div class="card">
            <h3>👥 2. Incoming Queue (FIFO)</h3>
            <p><a href="/dequeue" class="btn">Process Next Task (Pop Left)</a></p>
            <ul>
                {% for task in queue %}
                    <li style="border-left-color: #f1c40f;">{{ task }} <span style="font-size: 11px; color: gray;">(Waiting)</span></li>
                {% endfor %}
            </ul>
        </div>

        <div class="card">
            <h3>📋 3. Master Array (Random Access)</h3>
            <p style="font-size: 12px; color: gray;">Tasks currently live in memory storage.</p>
            <ul>
                {% for task in array %}
                    <li style="border-left-color: #2ecc71;">
                        {{ task }}
                        <a href="/delete/{{ task.task_id }}" class="btn btn-danger" style="padding: 4px 8px; font-size: 12px;">Delete</a>
                    </li>
                {% endfor %}
            </ul>
        </div>

        <div class="card">
            <h3>📚 4. Undo History Stack (LIFO)</h3>
            <p style="font-size: 12px; color: gray;">Top of stack is at the bottom (Last In).</p>
            <ul>
                {% for task in stack %}
                    <li style="border-left-color: #e74c3c;">{{ task }}</li>
                {% endfor %}
            </ul>
        </div>

    </div>

</body>
</html>
"""

if __name__ == '__main__':
    # Run server locally on http://127.0.0.1:5000/
    app.run(debug=True)