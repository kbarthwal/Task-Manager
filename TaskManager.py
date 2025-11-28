import json
import os
import hashlib
from getpass import getpass
from datetime import datetime

# File paths
USERS_FILE = "users.json"
TASKS_DIR = "tasks"

# Create tasks directory if it doesn't exist
if not os.path.exists(TASKS_DIR):
    os.makedirs(TASKS_DIR)

# Helper: Hash password using SHA-256
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# Load users from file
def load_users():
    if not os.path.exists(USERS_FILE):
        return {}
    with open(USERS_FILE, "r") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}
    return {}

# Save users to file
def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=4)

# Register a new user
def register():
    print("\n=== Register ===")
    username = input("Enter username: ").strip()
    if not username:
        print("Username cannot be empty!")
        return False

    users = load_users()
    if username in users:
        print("Username already exists! Please choose another.")
        return False

    password = getpass("Enter password: ")
    confirm_password = getpass("Confirm password: ")

    if password != confirm_password:
        print("Passwords do not match!")
        return False

    if len(password) < 4:
        print("Password must be at least 4 characters long!")
        return False

    hashed_pw = hash_password(password)
    users[username] = hashed_pw
    save_users(users)

    # Create empty task file for the user
    task_file = os.path.join(TASKS_DIR, f"{username}_tasks.json")
    with open(task_file, "w") as f:
        json.dump([], f)

    print(f"User '{username}' registered successfully!")
    return True

# Login user
def login():
    print("\n=== Login ===")
    username = input("Enter username: ").strip()
    if not username:
        print("Username cannot be empty!")
        return None

    password = getpass("Enter password: ")

    users = load_users()
    if username not in users:
        print("Invalid username or password!")
        return None

    if users[username] != hash_password(password):
        print("Invalid username or password!")
        return None

    print(f"Welcome back, {username}!")
    return username

# Load tasks for a specific user
def load_tasks(username):
    task_file = os.path.join(TASKS_DIR, f"{username}_tasks.json")
    if not os.path.exists(task_file):
        return []
    with open(task_file, "r") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []
    return []

# Save tasks for a user
def save_tasks(username, tasks):
    task_file = os.path.join(TASKS_DIR, f"{username}_tasks.json")
    with open(task_file, "w") as f:
        json.dump(tasks, f, indent=4)

# Generate unique task ID
def generate_task_id(tasks):
    return len(tasks) + 1

# Add a new task
def add_task(username):
    print("\n=== Add New Task ===")
    description = input("Enter task description: ").strip()
    if not description:
        print("Task description cannot be empty!")
        return

    tasks = load_tasks(username)
    task_id = generate_task_id(tasks)
    new_task = {
        "id": task_id,
        "description": description,
        "status": "Pending",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    tasks.append(new_task)
    save_tasks(username, tasks)
    print(f"Task added successfully! (ID: {task_id})")

# View all tasks
def view_tasks(username):
    tasks = load_tasks(username)
    print("\n=== Your Tasks ===")
    if not tasks:
        print("No tasks found. Add one!")
        return

    print("-" * 60)
    print(f"{'ID':<5} {'Status':<12} {'Description':<40} {'Created'}")
    print("-" * 60)
    for task in tasks:
        status = "✓ Completed" if task["status"] == "Completed" else "○ Pending"
        print(f"{task['id']:<5} {status:<12} {task['description']:<40} {task['created_at']}")
    print("-" * 60)

# Mark task as completed
def complete_task(username):
    view_tasks(username)
    tasks = load_tasks(username)
    if not tasks:
        return

    try:
        task_id = int(input("\nEnter Task ID to mark as completed: "))
    except ValueError:
        print("Invalid ID!")
        return

    for task in tasks:
        if task["id"] == task_id:
            if task["status"] == "Completed":
                print("Task is already completed!")
            else:
                task["status"] = "Completed"
                save_tasks(username, tasks)
                print(f"Task {task_id} marked as completed!")
            return

    print("Task ID not found!")

# Delete a task
def delete_task(username):
    view_tasks(username)
    tasks = load_tasks(username)
    if not tasks:
        return

    try:
        task_id = int(input("\nEnter Task ID to delete: "))
    except ValueError:
        print("Invalid ID!")
        return

    for i, task in enumerate(tasks):
        if task["id"] == task_id:
            confirm = input(f"Are you sure you want to delete task '{task['description']}'? (y/N): ")
            if confirm.lower() == 'y':
                tasks.pop(i)
                # Reassign IDs to keep them sequential (optional)
                for idx, t in enumerate(tasks):
                    t["id"] = idx + 1
                save_tasks(username, tasks)
                print(f"Task {task_id} deleted successfully!")
            else:
                print("Deletion cancelled.")
            return

    print("Task ID not found!")

# Main menu for logged-in user
def task_manager_menu(username):
    while True:
        print("\n" + "="*40)
        print(f"   Task Manager - {username}")
        print("="*40)
        print("1. Add Task")
        print("2. View Tasks")
        print("3. Mark Task as Completed")
        print("4. Delete Task")
        print("5. Logout")
        print("-" * 40)

        choice = input("Choose an option (1-5): ").strip()

        if choice == "1":
            add_task(username)
        elif choice == "2":
            view_tasks(username)
        elif choice == "3":
            complete_task(username)
        elif choice == "4":
            delete_task(username)
        elif choice == "5":
            print("Logged out successfully!")
            break
        else:
            print("Invalid choice! Please try again.")

# Main program loop
def main():
    print("Welcome to Task Manager!")

    while True:
        print("\n1. Register")
        print("2. Login")
        print("3. Exit")

        choice = input("Choose (1-3): ").strip()

        if choice == "1":
            register()
        elif choice == "2":
            logged_in_user = login()
            if logged_in_user:
                task_manager_menu(logged_in_user)
        elif choice == "3":
            print("Thank you for using Task Manager. Goodbye!")
            break
        else:
            print("Invalid choice!")

if __name__ == "__main__":
    main()