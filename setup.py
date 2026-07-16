import os
import sys
import subprocess


def main():
    print("=" * 60)
    print("  Initializing Credit Risk Project Setup")
    print("=" * 60)

    # Automatically navigate to the directory where this script is located
    project_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(project_dir)
    print(f"Working Directory set to: {project_dir}")

    # 1. Install requirements
    print("\n[STEP 1/3] Installing dependencies from requirements.txt...")
    if not os.path.exists("requirements.txt"):
        print("\n[ERROR] requirements.txt not found in the current directory!")
        input("\nPress Enter to exit...")
        sys.exit(1)

    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("Dependencies installed successfully!")
    except subprocess.CalledProcessError as e:
        print(f"\n[ERROR] Failed to install dependencies: {e}")
        input("\nPress Enter to exit...")
        sys.exit(1)

    # 2. Run migrations
    print("\n[STEP 2/3] Setting up database migrations...")
    if not os.path.exists("manage.py"):
        print("\n[ERROR] manage.py not found! Are you in the correct project directory?")
        input("\nPress Enter to exit...")
        sys.exit(1)

    try:
        subprocess.check_call([sys.executable, "manage.py", "migrate"])
        print("Database migrations applied successfully!")
    except subprocess.CalledProcessError as e:
        print(f"\n[ERROR] Failed to run database migrations: {e}")
        input("\nPress Enter to exit...")
        sys.exit(1)

    # 3. Train the model
    print("\n[STEP 3/3] Training the Credit Risk Assessment model...")
    train_script = os.path.join("predictor", "train_model.py")
    if not os.path.exists(train_script):
        print(f"\n[ERROR] Model training script not found at {train_script}!")
        input("\nPress Enter to exit...")
        sys.exit(1)

    try:
        subprocess.check_call([sys.executable, train_script])
        print("Model trained and saved successfully!")
    except subprocess.CalledProcessError as e:
        print(f"\n[ERROR] Failed to train the model: {e}")
        input("\nPress Enter to exit...")
        sys.exit(1)

    # 4. Delete this setup script since everything completed successfully
    print("\nCleaning up setup script...")
    try:
        script_path = os.path.abspath(__file__)
        os.remove(script_path)
        print("Setup script deleted successfully.")
    except Exception as e:
        print(f"Warning: Could not delete setup script: {e}")

    print("\n" + "=" * 60)
    print("  Setup complete! Run 'python run_app.py' to start the project.")
    print("=" * 60 + "\n")




if __name__ == "__main__":
    main()
