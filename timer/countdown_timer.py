import curses
import time
from datetime import timedelta

# ASCII art for large digits, using a block character for a solid look.
# Each "big digit" is represented as a list of strings.
SOLID_CHAR = "\u2588"
EMPTY_CHAR = " "
BIG_DIGITS = {
    '0': [
        f"{EMPTY_CHAR}{SOLID_CHAR*3}{EMPTY_CHAR}",
        f"{SOLID_CHAR}{EMPTY_CHAR*3}{SOLID_CHAR}",
        f"{SOLID_CHAR}{EMPTY_CHAR*3}{SOLID_CHAR}",
        f"{SOLID_CHAR}{EMPTY_CHAR*3}{SOLID_CHAR}",
        f"{EMPTY_CHAR}{SOLID_CHAR*3}{EMPTY_CHAR}"
    ],
    '1': [
        f"{EMPTY_CHAR*2}{SOLID_CHAR}{EMPTY_CHAR*2}",
        f"{EMPTY_CHAR}{SOLID_CHAR*2}{EMPTY_CHAR*2}",
        f"{EMPTY_CHAR*2}{SOLID_CHAR}{EMPTY_CHAR*2}",
        f"{EMPTY_CHAR*2}{SOLID_CHAR}{EMPTY_CHAR*2}",
        f"{EMPTY_CHAR}{SOLID_CHAR*3}{EMPTY_CHAR}"
    ],
    '2': [
        f"{EMPTY_CHAR}{SOLID_CHAR*3}{EMPTY_CHAR}",
        f"{SOLID_CHAR}{EMPTY_CHAR*3}{SOLID_CHAR}",
        f"{EMPTY_CHAR*3}{SOLID_CHAR*2}",
        f"{EMPTY_CHAR}{SOLID_CHAR}{EMPTY_CHAR*3}",
        f"{SOLID_CHAR*5}"
    ],
    '3': [
        f"{SOLID_CHAR*4}{EMPTY_CHAR}",
        f"{EMPTY_CHAR*4}{SOLID_CHAR}",
        f"{EMPTY_CHAR*2}{SOLID_CHAR*2}{EMPTY_CHAR}",
        f"{EMPTY_CHAR*4}{SOLID_CHAR}",
        f"{SOLID_CHAR*4}{EMPTY_CHAR}"
    ],
    '4': [
        f"{SOLID_CHAR}{EMPTY_CHAR*2}{SOLID_CHAR}{EMPTY_CHAR}",
        f"{SOLID_CHAR}{EMPTY_CHAR*2}{SOLID_CHAR}{EMPTY_CHAR}",
        f"{SOLID_CHAR*5}",
        f"{EMPTY_CHAR*3}{SOLID_CHAR}{EMPTY_CHAR}",
        f"{EMPTY_CHAR*3}{SOLID_CHAR}{EMPTY_CHAR}"
    ],
    '5': [
        f"{SOLID_CHAR*5}",
        f"{SOLID_CHAR}{EMPTY_CHAR*4}",
        f"{SOLID_CHAR*4}{EMPTY_CHAR}",
        f"{EMPTY_CHAR*4}{SOLID_CHAR}",
        f"{SOLID_CHAR*4}{EMPTY_CHAR}"
    ],
    '6': [
        f"{EMPTY_CHAR}{SOLID_CHAR*3}{EMPTY_CHAR}",
        f"{SOLID_CHAR}{EMPTY_CHAR*4}",
        f"{SOLID_CHAR*4}{EMPTY_CHAR}",
        f"{SOLID_CHAR}{EMPTY_CHAR*3}{SOLID_CHAR}",
        f"{EMPTY_CHAR}{SOLID_CHAR*3}{EMPTY_CHAR}"
    ],
    '7': [
        f"{SOLID_CHAR*5}",
        f"{EMPTY_CHAR*4}{SOLID_CHAR}",
        f"{EMPTY_CHAR*3}{SOLID_CHAR}{EMPTY_CHAR}",
        f"{EMPTY_CHAR*2}{SOLID_CHAR}{EMPTY_CHAR*2}",
        f"{EMPTY_CHAR}{SOLID_CHAR}{EMPTY_CHAR*3}"
    ],
    '8': [
        f"{EMPTY_CHAR}{SOLID_CHAR*3}{EMPTY_CHAR}",
        f"{SOLID_CHAR}{EMPTY_CHAR*3}{SOLID_CHAR}",
        f"{EMPTY_CHAR}{SOLID_CHAR*3}{EMPTY_CHAR}",
        f"{SOLID_CHAR}{EMPTY_CHAR*3}{SOLID_CHAR}",
        f"{EMPTY_CHAR}{SOLID_CHAR*3}{EMPTY_CHAR}"
    ],
    '9': [
        f"{EMPTY_CHAR}{SOLID_CHAR*3}{EMPTY_CHAR}",
        f"{SOLID_CHAR}{EMPTY_CHAR*3}{SOLID_CHAR}",
        f"{EMPTY_CHAR}{SOLID_CHAR*4}",
        f"{EMPTY_CHAR*4}{SOLID_CHAR}",
        f"{EMPTY_CHAR}{SOLID_CHAR*3}{EMPTY_CHAR}"
    ],
    ':': [
        f"{EMPTY_CHAR*5}",
        f"{EMPTY_CHAR*2}{SOLID_CHAR}{EMPTY_CHAR*2}",
        f"{EMPTY_CHAR*5}",
        f"{EMPTY_CHAR*2}{SOLID_CHAR}{EMPTY_CHAR*2}",
        f"{EMPTY_CHAR*5}"
    ]
}


def main(stdscr):
    """
    Main function to run the countdown timer TUI.
    Wrapped by curses.wrapper to handle terminal setup and teardown.
    """
    # Hide the cursor
    curses.curs_set(0)
    # Don't wait for the user to press a key
    stdscr.nodelay(1)
    stdscr.timeout(100)  # Refresh every 100ms

    if not hasattr(curses, 'total_seconds'):
        stdscr.addstr(0, 0, "Error: Duration not provided. Press any key to exit.")
        stdscr.getch()
        return

    total_seconds = curses.total_seconds
    end_time = time.time() + total_seconds

    # Define big digit dimensions once
    DIGIT_HEIGHT = len(BIG_DIGITS['0'])
    DIGIT_WIDTH = len(BIG_DIGITS['0'][0])
    CHAR_SPACING = 2  # Spaces between big digits for clarity

    while time.time() < end_time:
        height, width = stdscr.getmaxyx()

        remaining_seconds = int(end_time - time.time())
        if remaining_seconds < 0:
            remaining_seconds = 0

        td = timedelta(seconds=remaining_seconds)
        days = td.days
        hours, rem = divmod(td.seconds, 3600)
        minutes, seconds = divmod(rem, 60)

        timer_str = f"{days:02d}:{hours:02d}:{minutes:02d}:{seconds:02d}"

        # Calculate total dimensions of the clock display
        total_width = (len(timer_str) * DIGIT_WIDTH) + ((len(timer_str) - 1) * CHAR_SPACING)
        total_height = DIGIT_HEIGHT

        # Centering calculations
        start_y = max(0, (height // 2) - (total_height // 2))
        start_x = max(0, (width // 2) - (total_width // 2))

        stdscr.clear()

        # Prepare and draw each row of the big display
        for i in range(DIGIT_HEIGHT):
            row_parts = []
            for char in timer_str:
                char_art = BIG_DIGITS.get(char, [EMPTY_CHAR * DIGIT_WIDTH] * DIGIT_HEIGHT)
                row_parts.append(char_art[i])

            full_row_str = (EMPTY_CHAR * CHAR_SPACING).join(row_parts)

            try:
                # Check bounds before drawing to prevent errors on small windows
                if start_y + i < height and start_x < width:
                    stdscr.addstr(start_y + i, start_x, full_row_str)
            except curses.error:
                # This catches errors if the string still goes past the right edge
                pass

        stdscr.refresh()

        key = stdscr.getch()
        if key == ord('q') or key == ord('Q'):
            break

        time.sleep(0.1)

    # --- Countdown Finished ---
    stdscr.clear()
    height, width = stdscr.getmaxyx()

    done_msg = "Time's up!"
    exit_msg = "Press any key to exit."

    msg_x = (width // 2) - (len(done_msg) // 2)
    exit_x = (width // 2) - (len(exit_msg) // 2)

    try:
        stdscr.addstr(height // 2 - 1, msg_x, done_msg)
        stdscr.addstr(height // 2 + 1, exit_x, exit_msg)
    except curses.error:
        pass

    stdscr.refresh()
    stdscr.nodelay(0)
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

            curses.total_seconds = total_seconds
            curses.wrapper(main)
            break
        except ValueError as e:
            print(f"Error: {e}. Please try again.")
        except KeyboardInterrupt:
            print("\nTimer cancelled by user.")
            break
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
            break


