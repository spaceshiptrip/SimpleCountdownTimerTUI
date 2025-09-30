import curses
import time
from datetime import timedelta

def main(stdscr):
    """
    Main function to run the countdown timer TUI.
    Wrapped by curses.wrapper to handle terminal setup and teardown.
    """
    # Hide the cursor
    curses.curs_set(0)
    # Don't wait for the user to press a key
    stdscr.nodelay(1)
    stdscr.timeout(100) # Refresh every 100ms

    # Get user input for the countdown duration
    # This happens *before* the main loop, so we need to set up a temporary window
    # or exit curses mode to get input, then re-enter.
    # A simpler way is to get it before calling the curses wrapper.
    # For this script, we'll assume the input is passed or hardcoded,
    # but the prompt logic is shown in the starter block below.

    # We will get the input outside the curses wrapper to keep it simple.
    # The calling code will handle this.
    # For demonstration, let's start with a value.
    # We expect total_seconds to be provided.

    # This part is a placeholder for where you'd get the input
    # In a real script, you'd get this from sys.argv or an input() prompt
    # before curses is initialized. See the __main__ block.

    if not hasattr(curses, 'total_seconds'):
        stdscr.addstr(0, 0, "Error: Duration not provided. Press any key to exit.")
        stdscr.getch()
        return

    total_seconds = curses.total_seconds

    end_time = time.time() + total_seconds

    while time.time() < end_time:
        # Get screen dimensions
        height, width = stdscr.getmaxyx()

        # Calculate remaining time
        remaining_seconds = int(end_time - time.time())
        if remaining_seconds < 0:
            remaining_seconds = 0

        td = timedelta(seconds=remaining_seconds)

        # Calculate days, hours, minutes, seconds from timedelta
        days = td.days
        hours, rem = divmod(td.seconds, 3600)
        minutes, seconds = divmod(rem, 60)

        # Format the countdown string
        timer_str = f"{days:02d}:{hours:02d}:{minutes:02d}:{seconds:02d}"

        # Centering calculations
        start_y = height // 2
        start_x = (width // 2) - (len(timer_str) // 2)

        # Clear the screen
        stdscr.clear()

        # Display the timer in the center
        try:
            stdscr.addstr(start_y, start_x, timer_str)
        except curses.error:
            # Handle cases where the window is too small
            pass

        # Refresh the screen
        stdscr.refresh()

        # Check for user input to quit
        key = stdscr.getch()
        if key == ord('q') or key == ord('Q'):
            break

        time.sleep(0.1) # sleep briefly to prevent high CPU usage

    # --- Countdown Finished ---
    stdscr.clear()
    height, width = stdscr.getmaxyx()

    # Final message
    done_msg = "Time's up!"
    exit_msg = "Press any key to exit."

    msg_x = (width // 2) - (len(done_msg) // 2)
    exit_x = (width // 2) - (len(exit_msg) // 2)

    try:
        stdscr.addstr(height // 2 - 1, msg_x, done_msg)
        stdscr.addstr(height // 2 + 1, exit_x, exit_msg)
    except curses.error:
        pass # Window too small

    stdscr.refresh()

    # Wait for any key press to exit
    stdscr.nodelay(0) # Make getch wait
    stdscr.getch()


if __name__ == '__main__':
    print("--- TUI Countdown Timer ---")
    print("Enter the duration for the countdown.")

    while True:
        try:
            duration_str = input("Enter time in DD:HH:MM:SS format: ")
            parts = list(map(int, duration_str.split(':')))
            if len(parts) != 4:
                raise ValueError("Invalid format. Please use DD:HH:MM:SS")

            days, hours, minutes, seconds = parts

            total_seconds = days * 86400 + hours * 3600 + minutes * 60 + seconds

            if total_seconds <= 0:
                raise ValueError("Total time must be positive.")

            # Pass total_seconds to the curses main function
            curses.total_seconds = total_seconds
            curses.wrapper(main)
            break
        except ValueError as e:
            print(f"Error: {e}. Please try again.")
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
            break

