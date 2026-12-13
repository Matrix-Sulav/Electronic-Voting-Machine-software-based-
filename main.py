import tkinter as tk
from tkinter import messagebox, simpledialog, font as tkfont
import os
from config import CANDIDATES, ADMIN_PASSWORD_SALT, ADMIN_PASSWORD_HASH
import database


class EVMApplication(tk.Tk):
    def __init__(self):
        super().__init__()

        database.initialize_results()

        self.title("Nepal Electronic Voting Machine (EVM) 2028")
        self.geometry("720x680")
        self.configure(bg="#f4f6f9")

        # Track our current logged-in voter context globally
        self.verified_voter_id = None
        self.photo_references = {}  # Keeps image references alive in memory

        # Bootstrap cross-platform native font configurations
        self.init_universal_fonts()

        # Permanent Top App Branding Banner Frame
        self.create_header()

        # Screen Wrapper State Controller
        self.container = tk.Frame(self, bg="#f4f6f9")
        self.container.pack(fill=tk.BOTH, expand=True, padx=30, pady=10)

        # Bootstrap: Display verification gateway instantly on startup
        self.show_verification_screen()

        # Permanent Fixed Bottom Footer Frame
        self.create_footer()

    def init_universal_fonts(self):
        """Maps font lookups directly to Tkinter's native cross-platform font aliases"""
        self.font_header = tkfont.nametofont("TkHeadingFont").copy()
        self.font_header.config(size=15, weight="bold")

        self.font_subtitle = tkfont.nametofont("TkDefaultFont").copy()
        self.font_subtitle.config(size=10, weight="normal")

        self.font_candidate_name = tkfont.nametofont("TkDefaultFont").copy()
        self.font_candidate_name.config(size=13, weight="bold")

        self.font_party_name = tkfont.nametofont("TkDefaultFont").copy()
        self.font_party_name.config(size=10, weight="normal")

        self.font_body = tkfont.nametofont("TkDefaultFont").copy()
        self.font_body.config(size=11, weight="normal")

        self.font_input = tkfont.nametofont("TkTextFont").copy()
        self.font_input.config(size=16, weight="bold")

        self.font_fixed = tkfont.nametofont("TkFixedFont").copy()
        self.font_fixed.config(size=11, weight="bold")

    def create_header(self):
        header_frame = tk.Frame(self, bg="#1e3a8a")
        header_frame.pack(fill=tk.X)

        title_label = tk.Label(
            header_frame,
            text="🇳🇵 Mock PRIME MINISTER ELECTION, NEPAL 2028 🇳🇵",
            font=self.font_header,
            bg="#1e3a8a",
            fg="white"
        )
        title_label.pack(pady=(15, 5))

        subtitle_label = tk.Label(
            header_frame,
            text="Election Commission Prototype - Multi-Screen Secure Gateway",
            font=self.font_subtitle,
            bg="#1e3a8a",
            fg="#93c5fd"
        )
        subtitle_label.pack(pady=(0, 15))

    def clear_container(self):
        """Clears all elements currently rendering inside our main layout frame."""
        for widget in self.container.winfo_children():
            widget.destroy()

    def create_cross_platform_button(self, parent, text, command, bg_color, fg_color, font_style, padx=20, pady=10):
        """Creates an OS-independent interactive tile to avoid the macOS background color bug"""
        btn_mock = tk.Label(
            parent,
            text=text,
            font=font_style,
            bg=bg_color,
            fg=fg_color,
            padx=padx,
            pady=pady,
            relief=tk.FLAT,
            cursor="hand2"
        )
        btn_mock.bind("<Button-1>", lambda event: command())
        return btn_mock

    def show_verification_screen(self):
        """Screen 1: Forces authentication checks prior to granting system access rights."""
        self.clear_container()
        self.verified_voter_id = None

        verify_card = tk.Frame(self.container, bg="white", bd=1, relief=tk.GROOVE)
        verify_card.pack(pady=60, padx=20, ipady=30, ipadx=20, fill=tk.X)

        icon_label = tk.Label(verify_card, text="🔒", font=self.font_header, bg="white")
        icon_label.pack(pady=10)

        prompt_lbl = tk.Label(
            verify_card,
            text="Voter Identity Access Check",
            font=self.font_candidate_name,
            bg="white",
            fg="#1e3a8a"
        )
        prompt_lbl.pack()

        info_lbl = tk.Label(
            verify_card,
            text="Please type your official 10-digit National ID (NIN) below to unlock your ballot paper:",
            font=self.font_subtitle,
            bg="white",
            fg="#4b5563",
            wraplength=450
        )
        info_lbl.pack(pady=(5, 20))

        self.id_entry = tk.Entry(verify_card, font=self.font_input, justify="center", width=22, bd=2, relief=tk.SOLID)
        self.id_entry.pack(pady=5)
        self.id_entry.focus_set()
        # Allow pressing Enter to submit, same as clicking the button
        self.id_entry.bind("<Return>", lambda event: self.process_verification())

        submit_btn = self.create_cross_platform_button(
            verify_card,
            text="Verify Identification",
            command=self.process_verification,
            bg_color="#10b981",
            fg_color="white",
            font_style=self.font_candidate_name
        )
        submit_btn.pack(pady=20)

    def process_verification(self):
        voter_input = self.id_entry.get().strip()

        if not voter_input.isdigit() or len(voter_input) != 10:
            messagebox.showerror("Invalid ID", "❌ Access Denied!\nNepal National ID must be exactly a 10-digit numeric value.")
            return

        # NEW: block entry to the ballot screen entirely if this ID has
        # already voted, instead of only catching it after a vote attempt.
        if database.has_voted(voter_input):
            messagebox.showerror(
                "Already Voted",
                "🚫 This National ID has already cast a vote.\nEach voter may only vote once."
            )
            return

        self.verified_voter_id = voter_input
        messagebox.showinfo("Identity Clear", "✅ Authorization Approved!\nYour secure terminal session ballot is now unlocked.")
        self.show_ballot_screen()

    def show_ballot_screen(self):
        """Screen 2: Simpler ballot menu embedded with photographic references directly."""
        self.clear_container()

        top_bar = tk.Frame(self.container, bg="#f4f6f9")
        top_bar.pack(fill=tk.X, pady=(10, 15))

        voter_lbl = tk.Label(
            top_bar,
            text=f"Active Voter Session: NIN-X-X-X-{self.verified_voter_id[-4:]}",
            font=self.font_subtitle,
            bg="#f4f6f9",
            fg="#16a34a"
        )
        voter_lbl.pack(side=tk.LEFT)

        logout_btn = self.create_cross_platform_button(
            top_bar,
            text="Cancel / Exit",
            command=self.show_verification_screen,
            bg_color="#ef4444",
            fg_color="white",
            font_style=self.font_subtitle,
            padx=10, pady=5
        )
        logout_btn.pack(side=tk.RIGHT)

        ballot_scroll_frame = tk.Frame(self.container, bg="#f4f6f9")
        ballot_scroll_frame.pack(fill=tk.BOTH, expand=True)

        for num, candidate_data in CANDIDATES.items():
            row_frame = tk.Frame(ballot_scroll_frame, bg="white", bd=1, relief=tk.GROOVE)
            row_frame.pack(fill=tk.X, pady=5)

            # Parsing logic: Handles if CANDIDATES dictionary format is a string or an object/tuple
            if isinstance(candidate_data, (tuple, list)):
                candidate_name = candidate_data[0]
                party_name = candidate_data[1]
            elif " (" in candidate_data:
                # If name data format contains parentheses like "KP Sharma Oli (CPN-UML)"
                candidate_name, party_name = candidate_data.split(" (", 1)
                party_name = party_name.replace(")", "")
            else:
                candidate_name = candidate_data
                party_name = "Independent / No Registered Affiliation"

            # Left serial numbers indicators
            num_label = tk.Label(row_frame, text=f"[{num}]", font=self.font_candidate_name, bg="white", fg="#1e3a8a", width=4)
            num_label.pack(side=tk.LEFT, padx=5)

            # PHOTOGRAPH INJECTION NODE
            photo_label = tk.Label(row_frame, text="[📷]", font=self.font_subtitle, width=8, height=3, bg="#e5e7eb", fg="#6b7280")
            photo_label.pack(side=tk.LEFT, padx=10, pady=5)

            image_path = os.path.join(os.path.dirname(__file__), "images", f"{num}.png")
            if os.path.exists(image_path):
                try:
                    img = tk.PhotoImage(file=image_path)
                    photo_label.config(image=img, width=64, height=64, bg="white")
                    self.photo_references[num] = img
                except Exception:
                    pass

            # Center Profile Text Stack Frame (Holds Candidate Name above Party Name)
            text_stack = tk.Frame(row_frame, bg="white")
            text_stack.pack(side=tk.LEFT, padx=10, anchor=tk.W)

            name_label = tk.Label(text_stack, text=candidate_name, font=self.font_candidate_name, bg="white", fg="#1f2937", anchor=tk.W, justify=tk.LEFT)
            name_label.pack(anchor=tk.W)

            party_label = tk.Label(text_stack, text=party_name, font=self.font_party_name, bg="white", fg="#4b5563", anchor=tk.W, justify=tk.LEFT)
            party_label.pack(anchor=tk.W, pady=(2, 0))

            # Right edge activation transaction execution buttons
            vote_btn = self.create_cross_platform_button(
                row_frame,
                text="VOTE 🗳️",
                command=lambda name=candidate_name: self.confirm_and_cast(name),
                bg_color="#2563eb",
                fg_color="white",
                font_style=self.font_candidate_name,
                padx=15, pady=10
            )
            vote_btn.pack(side=tk.RIGHT, padx=15)

    def confirm_and_cast(self, candidate_name):
        confirm = messagebox.askyesno(
            "Final Step",
            f"Are you sure you want to cast your ballot for:\n\n👉 {candidate_name}?"
        )
        if confirm:
            status = database.cast_vote(self.verified_voter_id, candidate_name)

            if status == "success":
                messagebox.showinfo("Success", "🎉 Vote securely recorded in the database!")
            elif status == "duplicate":
                # This is a safety-net in case someone reached this screen
                # via two rapid sessions with the same ID; the primary
                # check already happens in process_verification().
                messagebox.showerror("Already Voted", "🚫 This National ID has already voted. Vote rejected.")
            else:
                messagebox.showerror("Error", "Could not complete the vote-write operation.")

            self.show_verification_screen()

    def create_footer(self):
        footer_frame = tk.Frame(self, bg="#e5e7eb")
        footer_frame.pack(fill=tk.X, side=tk.BOTTOM)

        admin_btn = self.create_cross_platform_button(
            footer_frame,
            text="Admin Panel",
            command=self.open_admin_panel,
            bg_color="#e5e7eb",
            fg_color="#6b7280",
            font_style=self.font_subtitle,
            padx=10, pady=5
        )
        admin_btn.pack(side=tk.RIGHT, padx=15, pady=5)

        info_label = tk.Label(footer_frame, text="Secure Device Terminal ID: #EVM-2028-NPL", font=self.font_subtitle, bg="#e5e7eb", fg="#9ca3af")
        info_label.pack(side=tk.LEFT, padx=15, pady=8)

    def open_admin_panel(self):
        password_input = simpledialog.askstring("Security Check", "Enter Government Official Admin Password:", show='*')
        if password_input is not None and database.verify_admin_password(password_input, ADMIN_PASSWORD_SALT, ADMIN_PASSWORD_HASH):
            results = database.get_results()
            total = database.total_votes_cast()

            results_window = tk.Toplevel(self)
            results_window.title("Official Audit Log Tally Counts")
            results_window.geometry("450x430")
            results_window.configure(bg="#ffffff")

            title = tk.Label(results_window, text="Live Certified Tallies", font=self.font_candidate_name, bg="#ffffff", fg="#dc2626")
            title.pack(pady=15)

            for candidate, counts in results.items():
                lbl = tk.Label(results_window, text=f"📊 {candidate.ljust(30)} : {counts} Votes", font=self.font_fixed, bg="#ffffff", fg="#1f2937")
                lbl.pack(anchor=tk.W, padx=40, pady=5)

            total_lbl = tk.Label(results_window, text=f"Total Votes Cast: {total}", font=self.font_candidate_name, bg="#ffffff", fg="#1e3a8a")
            total_lbl.pack(pady=(15, 5))

            button_row = tk.Frame(results_window, bg="#ffffff")
            button_row.pack(pady=(5, 20))

            chart_btn = self.create_cross_platform_button(
                button_row,
                text="📊 View Charts",
                command=self.open_chart_dashboard,
                bg_color="#2563eb",
                fg_color="white",
                font_style=self.font_subtitle,
                padx=15, pady=8
            )
            chart_btn.pack(side=tk.LEFT, padx=8)

            close_btn = self.create_cross_platform_button(
                button_row,
                text="Close Dashboard",
                command=results_window.destroy,
                bg_color="#374151",
                fg_color="white",
                font_style=self.font_subtitle,
                padx=15, pady=8
            )
            close_btn.pack(side=tk.LEFT, padx=8)
        elif password_input is not None:
            messagebox.showerror("Access Denied", "Invalid system clearance parameters.")

    def open_chart_dashboard(self):
        """Opens a separate window with a LIVE-updating bar chart of vote
        tallies, drawn on a Tkinter Canvas (no extra libraries required).
        The chart re-queries the database and redraws itself automatically
        every second while the window stays open.
        """
        chart_window = tk.Toplevel(self)
        chart_window.title("Live Vote Chart Dashboard")
        chart_window.geometry("560x460")
        chart_window.configure(bg="#ffffff")

        header = tk.Label(
            chart_window,
            text="📈 Live Vote Dashboard",
            font=self.font_candidate_name,
            bg="#ffffff",
            fg="#1e3a8a"
        )
        header.pack(pady=(15, 0))

        status_lbl = tk.Label(
            chart_window,
            text="Auto-refreshing every 1s...",
            font=self.font_subtitle,
            bg="#ffffff",
            fg="#6b7280"
        )
        status_lbl.pack(pady=(0, 10))

        canvas = tk.Canvas(chart_window, width=520, height=350, bg="#f9fafb", highlightthickness=1, highlightbackground="#e5e7eb")
        canvas.pack(padx=15, pady=5)

        bar_colors = ["#2563eb", "#16a34a", "#f59e0b", "#dc2626", "#7c3aed", "#0891b2", "#db2777"]

        # Keep a handle to the scheduled `after` callback so it can be
        # cancelled cleanly when the window is closed (otherwise Tkinter
        # keeps trying to redraw a destroyed window and throws errors).
        refresh_job = {"id": None}

        def draw_chart():
            canvas.delete("all")
            results = database.get_results()
            total = database.total_votes_cast()

            max_votes = max(results.values()) if results and max(results.values()) > 0 else 1
            names = list(results.keys())
            n = len(names)

            chart_width = 520
            chart_height = 350
            top_margin = 20
            bottom_margin = 55
            usable_height = chart_height - top_margin - bottom_margin

            slot_width = chart_width / max(n, 1)
            bar_width = slot_width * 0.5

            for i, name in enumerate(names):
                count = results[name]
                bar_height = (count / max_votes) * usable_height
                x_center = slot_width * i + slot_width / 2
                x0 = x_center - bar_width / 2
                x1 = x_center + bar_width / 2
                y1 = chart_height - bottom_margin
                y0 = y1 - bar_height

                color = bar_colors[i % len(bar_colors)]
                canvas.create_rectangle(x0, y0, x1, y1, fill=color, outline="")

                # Vote count above the bar
                canvas.create_text(x_center, y0 - 12, text=str(count), font=self.font_subtitle, fill="#1f2937")

                # Candidate name below the bar (wrapped to fit the slot)
                canvas.create_text(
                    x_center, y1 + 20,
                    text=name, font=self.font_subtitle, fill="#374151",
                    width=slot_width - 4, justify=tk.CENTER
                )

            status_lbl.config(text=f"Total votes: {total}  |  Auto-refreshing every 1s...")

            # Schedule the next redraw; store the id so we can cancel it later.
            refresh_job["id"] = chart_window.after(1000, draw_chart)

        def on_close():
            if refresh_job["id"] is not None:
                chart_window.after_cancel(refresh_job["id"])
            chart_window.destroy()

        chart_window.protocol("WM_DELETE_WINDOW", on_close)

        close_btn = self.create_cross_platform_button(
            chart_window,
            text="Close Chart",
            command=on_close,
            bg_color="#374151",
            fg_color="white",
            font_style=self.font_subtitle,
            padx=15, pady=8
        )
        close_btn.pack(pady=15)

        draw_chart()


if __name__ == "__main__":
    app = EVMApplication()
    app.mainloop()
