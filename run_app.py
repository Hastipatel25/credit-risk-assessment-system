import os
import sys
import subprocess
import time
import webbrowser
import threading


def open_browser():
    time.sleep(3)
    print("\nOpening web browser at http://127.0.0.1:8000/ ...")
    webbrowser.open("http://127.0.0.1:8000/")


def main():
    print("=" * 60)
    print("  Starting Credit Risk Project Server")
    print("=" * 60)

    # Automatically navigate to the directory where this script is located
    project_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(project_dir)
    print(f"Working Directory set to: {project_dir}")

    # Start a thread to open the browser once the server starts
    threading.Thread(target=open_browser, daemon=True).start()

    # Run the server
    print("\n" + "=" * 60)
    print("  Starting project server. Press Ctrl+C to stop.")
    print("=" * 60 + "\n")
    try:
        subprocess.check_call([sys.executable, "manage.py", "runserver"])
    except KeyboardInterrupt:
        print("\nServer stopped by user.")
    except Exception as e:
        print(f"\n[ERROR] Server crashed: {e}")
        input("\nPress Enter to exit...")


if __name__ == "__main__":
    main()
