import tkinter as tk
from tkinter import ttk

try:
    from tkintermapview import TkinterMapView  # type: ignore[import-not-found]
except ImportError:
    class TkinterMapView(tk.Frame):
        """Lightweight fallback used when tkintermapview is not installed."""

        def __init__(self, master=None, **kwargs):
            kwargs.pop("corner_radius", None)
            super().__init__(master, **kwargs)
            tk.Label(
                self,
                text="Map unavailable: install the 'tkintermapview' package.",
                bg="#F8FAFC",
                fg="#64748B",
                justify="center",
                wraplength=300
            ).pack(expand=True)

        def set_position(self, *args):
            pass

        def set_zoom(self, *args):
            pass

        def add_left_click_map_command(self, *args):
            pass

        def set_marker(self, *args, **kwargs):
            return None

        def delete_all_marker(self):
            pass

from database import connect_db
from security import hash_password, verify_password
from maps import geocode, reverse_geocode, route_distance_km
from fare import calculate_fares, valid_fare
from config import *


# MESSAGE COLOURS
ERROR_COLOR = "#DC2626"
SUCCESS_COLOR = "#16A34A"


class TaxiApp:

    def __init__(self, root):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("1100x740")
        self.root.minsize(900, 650)
        self.root.configure(bg=BG)

        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("TCombobox", padding=7)

        self.user = None
        self.show_login()

    # ---------------- GENERAL FUNCTIONS ----------------

    def clear(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def heading(self, parent, title, subtitle=""):
        tk.Label(
            parent,
            text=title,
            bg=BG,
            fg=DARK,
            font=("Segoe UI", 23, "bold")
        ).pack(anchor="w", pady=(0, 4))

        if subtitle:
            tk.Label(
                parent,
                text=subtitle,
                bg=BG,
                fg=MUTED,
                font=("Segoe UI", 10)
            ).pack(anchor="w", pady=(0, 18))

    def button(self, parent, text, command, color=PRIMARY):
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg=WHITE,
            activebackground=DARK,
            activeforeground=WHITE,
            relief="flat",
            bd=0,
            cursor="hand2",
            font=("Segoe UI", 10, "bold"),
            padx=17,
            pady=10
        )

    def field(self, parent, label, show=None):
        tk.Label(
            parent,
            text=label,
            bg=WHITE,
            fg=TEXT,
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w", pady=(10, 4))

        entry = tk.Entry(
            parent,
            font=("Segoe UI", 11),
            relief="solid",
            bd=1,
            highlightthickness=1,
            highlightbackground="#DCE7E5",
            show=show
        )

        entry.pack(fill="x", ipady=8)
        return entry

    # Inline message helper
    def message(self, parent, variable):
        label = tk.Label(
            parent,
            textvariable=variable,
            bg=WHITE,
            fg=ERROR_COLOR,
            font=("Segoe UI", 9),
            wraplength=350,
            justify="left"
        )
        label.pack(anchor="w", pady=5)
        return label

    # Change message and its colour
    def show_message(self, variable, label, text, success=False):
        variable.set(text)

        if success:
            label.config(fg=SUCCESS_COLOR)
        else:
            label.config(fg=ERROR_COLOR)

    # ---------------- LOGIN PAGE ----------------

    def show_login(self):
        self.clear()

        outer = tk.Frame(self.root, bg=BG)
        outer.pack(expand=True, fill="both", padx=25, pady=25)

        panel = tk.Frame(
            outer,
            bg=WHITE,
            padx=42,
            pady=32,
            highlightbackground="#DCE7E5",
            highlightthickness=1
        )

        panel.place(
            relx=.5,
            rely=.5,
            anchor="center",
            width=440
        )

        tk.Label(
            panel,
            text="RIDE",
            bg=WHITE,
            fg=PRIMARY,
            font=("Segoe UI", 14, "bold")
        ).pack(anchor="w")

        tk.Label(
            panel,
            text="Welcome back",
            bg=WHITE,
            fg=DARK,
            font=("Segoe UI", 24, "bold")
        ).pack(anchor="w", pady=(4, 2))

        tk.Label(
            panel,
            text="Sign in to continue to your dashboard",
            bg=WHITE,
            fg=MUTED
        ).pack(anchor="w", pady=(0, 14))

        self.login_email = self.field(panel, "Email")
        self.login_password = self.field(
            panel, "Password", show="•"
        )

        tk.Label(
            panel,
            text="Login as",
            bg=WHITE,
            fg=TEXT,
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w", pady=(12, 4))

        self.login_role = ttk.Combobox(
            panel,
            values=["Customer", "Driver", "Admin"],
            state="readonly",
            font=("Segoe UI", 10)
        )

        self.login_role.set("Customer")
        self.login_role.pack(fill="x", ipady=5)

        self.login_error = tk.StringVar()

        self.login_message_label = self.message(
            panel, self.login_error
        )

        self.button(
            panel,
            "LOGIN",
            self.login,
            color=PRIMARY
        ).pack(fill="x", pady=(10, 8))

        row = tk.Frame(panel, bg=WHITE)
        row.pack(fill="x")

        tk.Label(
            row,
            text="New customer?",
            bg=WHITE,
            fg=MUTED
        ).pack(side="left")

        tk.Button(
            row,
            text="Create account",
            command=self.show_register,
            bg=WHITE,
            fg=PRIMARY,
            relief="flat",
            bd=0,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2"
        ).pack(side="left", padx=5)

    # ---------------- REGISTRATION PAGE ----------------

    def show_register(self):
        self.clear()

        panel = tk.Frame(
            self.root,
            bg=WHITE,
            padx=42,
            pady=28,
            highlightbackground="#DCE7E5",
            highlightthickness=1
        )

        panel.place(
            relx=.5,
            rely=.5,
            anchor="center",
            width=460
        )

        tk.Label(
            panel,
            text="CUSTOMER REGISTRATION",
            bg=WHITE,
            fg=PRIMARY,
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w")

        tk.Label(
            panel,
            text="Create your account",
            bg=WHITE,
            fg=DARK,
            font=("Segoe UI", 22, "bold")
        ).pack(anchor="w", pady=(5, 10))

        self.reg_name = self.field(panel, "Full name")
        self.reg_email = self.field(panel, "Email")
        self.reg_password = self.field(
            panel, "Password", show="•"
        )
        self.reg_confirm = self.field(
            panel, "Confirm password", show="•"
        )

        self.reg_error = tk.StringVar()

        self.reg_message_label = self.message(
            panel, self.reg_error
        )

        self.button(
            panel,
            "REGISTER AS CUSTOMER",
            self.register
        ).pack(fill="x", pady=(8, 8))

        tk.Button(
            panel,
            text="Back to login",
            command=self.show_login,
            bg=WHITE,
            fg=PRIMARY,
            relief="flat",
            bd=0
        ).pack(anchor="center")

    def register(self):

        name = self.reg_name.get().strip()
        email = self.reg_email.get().strip().lower()
        password = self.reg_password.get()
        confirm = self.reg_confirm.get()

        if not all((name, email, password, confirm)):
            self.show_message(
                self.reg_error,
                self.reg_message_label,
                "Please complete all fields."
            )
            return

        if "@" not in email or "." not in email:
            self.show_message(
                self.reg_error,
                self.reg_message_label,
                "Please enter a valid email address."
            )
            return

        if password != confirm:
            self.show_message(
                self.reg_error,
                self.reg_message_label,
                "Passwords do not match."
            )
            return

        if len(password) < 6:
            self.show_message(
                self.reg_error,
                self.reg_message_label,
                "Password must contain at least 6 characters."
            )
            return

        conn = None

        try:
            conn = connect_db()
            cur = conn.cursor()

            cur.execute(
                """
                INSERT INTO users
                (full_name, email, password_hash, role)
                VALUES (%s, %s, %s, 'customer')
                """,
                (name, email, hash_password(password))
            )

            conn.commit()

            self.show_login()

            self.show_message(
                self.login_error,
                self.login_message_label,
                "Registration successful! Please log in.",
                success=True
            )

        except Exception as exc:

            if conn:
                try:
                    conn.rollback()
                except Exception:
                    pass

            error_text = str(exc)

            if "Duplicate entry" in error_text:
                error_message = (
                    "This email address is already registered. "
                    "Please use another email."
                )
            else:
                error_message = f"Registration error: {error_text}"

            self.show_message(
                self.reg_error,
                self.reg_message_label,
                error_message
            )

        finally:
            if conn:
                conn.close()

    # ---------------- LOGIN FUNCTION ----------------

    def login(self):

        email = self.login_email.get().strip().lower()
        password = self.login_password.get()
        role = self.login_role.get().lower()

        if not email or not password:
            self.show_message(
                self.login_error,
                self.login_message_label,
                "Enter your email and password."
            )
            return

        conn = None

        try:
            conn = connect_db()
            cur = conn.cursor(dictionary=True)

            cur.execute(
                "SELECT * FROM users WHERE email=%s",
                (email,)
            )

            user = cur.fetchone()

            if (
                not user
                or user["role"] != role
                or not verify_password(
                    password, user["password_hash"]
                )
            ):

                self.show_message(
                    self.login_error,
                    self.login_message_label,
                    "Invalid email, password, or selected role."
                )
                return

            self.user = user

            if role == "customer":
                self.customer_dashboard()

            elif role == "driver":
                self.driver_dashboard()

            else:
                self.admin_dashboard()

        except Exception as exc:

            self.show_message(
                self.login_error,
                self.login_message_label,
                f"Login failed: {exc}"
            )

        finally:
            if conn:
                conn.close()

    # ---------------- DASHBOARD TOP BAR ----------------

    def topbar(self, title):

        bar = tk.Frame(
            self.root,
            bg=WHITE,
            padx=22,
            pady=13
        )

        bar.pack(fill="x")

        tk.Label(
            bar,
            text=title,
            bg=WHITE,
            fg=DARK,
            font=("Segoe UI", 17, "bold")
        ).pack(side="left")

        tk.Label(
            bar,
            text=f"{self.user['full_name']}  •  {self.user['role'].title()}",
            bg=WHITE,
            fg=MUTED
        ).pack(side="left", padx=18)

        self.button(
            bar,
            "LOG OUT",
            self.show_login,
            color=DARK
        ).pack(side="right")

    # ---------------- CUSTOMER DASHBOARD ----------------

    def customer_dashboard(self):

        self.clear()
        self.topbar("Customer Dashboard")

        body = tk.Frame(
            self.root,
            bg=BG,
            padx=22,
            pady=18
        )

        body.pack(fill="both", expand=True)

        left = tk.Frame(
            body,
            bg=WHITE,
            padx=18,
            pady=16
        )

        left.pack(
            side="left",
            fill="y",
            padx=(0, 15)
        )

        tk.Label(
            left,
            text="Book your ride",
            bg=WHITE,
            fg=DARK,
            font=("Segoe UI", 17, "bold")
        ).pack(anchor="w")

        self.pickup = self.field(left, "Pickup location")
        self.drop = self.field(left, "Drop location")

# Store locations selected from the map
        self.pickup_coords = None
        self.drop_coords = None

# Map selection mode
        self.map_selection_mode = None

        self.map_instruction = tk.StringVar(
            value="Choose a location using the map."
        )

        tk.Label(
            left,
            textvariable=self.map_instruction,
            bg=WHITE,
            fg=PRIMARY,
            wraplength=290,
            justify="left"
        ).pack(anchor="w", pady=(8, 4))

        self.button(
            left,
            "📍 CHOOSE PICKUP ON MAP",
            self.select_pickup_on_map
        ).pack(fill="x", pady=4)

        self.button(
            left,
            "📍 CHOOSE DESTINATION ON MAP",
            self.select_drop_on_map
        ).pack(fill="x", pady=4)


        self.fare_info = tk.StringVar(
            value="Enter locations and calculate route distance."
        )

        tk.Label(
            left,
            textvariable=self.fare_info,
            bg=WHITE,
            fg=TEXT,
            justify="left",
            wraplength=290
        ).pack(anchor="w", pady=12)

        self.customer_fare = self.field(
            left, "Your offer (Rs.)"
        )

        self.customer_error = tk.StringVar()

        self.customer_message_label = self.message(
            left, self.customer_error
        )

        self.button(
            left,
            "CALCULATE DISTANCE & FARE",
            self.calculate_customer_route
        ).pack(fill="x", pady=5)

        self.button(
            left,
            "REQUEST RIDE",
            self.create_booking
        ).pack(fill="x", pady=5)

        self.button(
            left,
            "REFRESH MY BOOKINGS",
            self.my_bookings,
            color=DARK
        ).pack(fill="x", pady=5)

        self.map = TkinterMapView(
            body,
            corner_radius=12
        )

        self.map.pack(
            side="left",
            fill="both",
            expand=True
        )

        self.map.set_position(27.7172, 85.3240)
        self.map.set_zoom(12)
        # Enable clicking on the map
        self.map.add_left_click_map_command(self.on_map_click)

        self.route_data = None

        self.my_bookings()

    # ---------------- ROUTE CALCULATION ----------------

    
    # ---------------- ROUTE CALCULATION ----------------

    def calculate_customer_route(self):

        try:

            pickup_text = self.pickup.get().strip()
            drop_text = self.drop.get().strip()

            if not pickup_text or not drop_text:
                raise ValueError(
                    "Please select both pickup and destination locations."
                )

            # Use map coordinates if the address still matches.
            # Otherwise, search for the manually entered address.

            if (
                self.pickup_coords
                and self.pickup_coords[2] == pickup_text
            ):
                p = self.pickup_coords
            else:
                p = geocode(pickup_text)

            if (
                self.drop_coords
                and self.drop_coords[2] == drop_text
            ):
                d = self.drop_coords
            else:
                d = geocode(drop_text)

            # Calculate driving distance
            km = route_distance_km(
                (p[0], p[1]),
                (d[0], d[1])
            )

            fares = calculate_fares(km)

            self.route_data = (p, d, km, fares)

            self.fare_info.set(
                f"Road distance: {km:.2f} km\n"
                f"Minimum: Rs. {fares['minimum']:.0f}\n"
                f"Suggested: Rs. {fares['suggested']:.0f}\n"
                f"Maximum: Rs. {fares['maximum']:.0f}"
            )

            self.customer_fare.delete(0, "end")
            self.customer_fare.insert(
                0, str(fares["suggested"])
            )

            # Show both selected locations on the map
            self.map.delete_all_marker()

            self.map.set_marker(
                p[0], p[1],
                text="Pickup"
            )

            self.map.set_marker(
                d[0], d[1],
                text="Destination"
            )

            self.map.set_position(p[0], p[1])
            self.map.set_zoom(12)

            self.show_message(
                self.customer_error,
                self.customer_message_label,
                "Route calculated successfully.",
                success=True
            )

        except Exception as exc:

            self.show_message(
                self.customer_error,
                self.customer_message_label,
                f"Route calculation failed: {exc}"
            )

    
    # ---------------- MAP LOCATION SELECTION ----------------

    def select_pickup_on_map(self):

        self.map_selection_mode = "pickup"

        self.map_instruction.set(
            "Now click on the map to select your PICKUP location."
        )


    def select_drop_on_map(self):

        self.map_selection_mode = "drop"

        self.map_instruction.set(
            "Now click on the map to select your DESTINATION."
        )


    def on_map_click(self, coordinates):

        if not self.map_selection_mode:
            self.map_instruction.set(
                "First choose Pickup or Destination."
            )
            return

        try:

            lat, lon = coordinates

            # Get the address of the clicked location
            address = reverse_geocode(lat, lon)

            if self.map_selection_mode == "pickup":

                self.pickup.delete(0, "end")
                self.pickup.insert(0, address)

                self.pickup_coords = (lat, lon, address)

                self.map.set_marker(
                    lat,
                    lon,
                    text="Pickup Location"
                )

                self.map_instruction.set(
                    "Pickup location selected successfully. "
                    "Now choose your destination."
                )

            elif self.map_selection_mode == "drop":

                self.drop.delete(0, "end")
                self.drop.insert(0, address)

                self.drop_coords = (lat, lon, address)

                self.map.set_marker(
                    lat,
                    lon,
                    text="Destination"
                )

                self.map_instruction.set(
                    "Destination selected successfully. "
                    "Now calculate your route."
                )

            self.map_selection_mode = None

        except Exception as exc:

            self.map_instruction.set(
                f"Could not get address: {exc}"
            )


    # ---------------- BOOK RIDE ----------------

    def create_booking(self):

        if not self.route_data:

            self.show_message(
                self.customer_error,
                self.customer_message_label,
                "Calculate the route first."
            )
            return

        p, d, km, fares = self.route_data

        conn = None

        try:

            amount = float(self.customer_fare.get())

            if not valid_fare(amount, km):

                self.show_message(
                    self.customer_error,
                    self.customer_message_label,
                    f"Fare must be between Rs. "
                    f"{fares['minimum']:.0f} and "
                    f"Rs. {fares['maximum']:.0f}."
                )
                return

            conn = connect_db()
            cur = conn.cursor()

            cur.execute(
                """
                INSERT INTO bookings(
                    customer_id,
                    pickup_location,
                    drop_location,
                    pickup_lat,
                    pickup_lon,
                    drop_lat,
                    drop_lon,
                    distance_km,
                    suggested_fare,
                    customer_fare
                )
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                """,
                (
                    self.user["user_id"],
                    p[2],
                    d[2],
                    p[0],
                    p[1],
                    d[0],
                    d[1],
                    km,
                    fares["suggested"],
                    amount
                )
            )

            conn.commit()

            self.show_message(
                self.customer_error,
                self.customer_message_label,
                "Ride booked successfully! Your request has been submitted.",
                success=True
            )

            self.my_bookings()

        except ValueError:

            self.show_message(
                self.customer_error,
                self.customer_message_label,
                "Please enter a valid fare amount."
            )

        except Exception as exc:

            self.show_message(
                self.customer_error,
                self.customer_message_label,
                f"Could not request ride: {exc}"
            )

        finally:
            if conn:
                conn.close()

    # ---------------- CUSTOMER BOOKING HISTORY ----------------

    def my_bookings(self):

        if not hasattr(self, "customer_error"):
            return

        conn = None

        try:

            conn = connect_db()
            cur = conn.cursor(dictionary=True)

            cur.execute(
                """
                SELECT booking_id,
                       pickup_location,
                       drop_location,
                       distance_km,
                       customer_fare,
                       agreed_fare,
                       booking_status
                FROM bookings
                WHERE customer_id=%s
                ORDER BY booking_id DESC
                """,
                (self.user["user_id"],)
            )

            rows = cur.fetchall()

            if hasattr(self, "booking_list"):
                if self.booking_list.winfo_exists():
                    self.booking_list.destroy()

            box = tk.Frame(self.root, bg=BG)
            box.pack(
                fill="x",
                padx=22,
                pady=(0, 10)
            )

            self.booking_list = box

            tk.Label(
                box,
                text="Your latest rides",
                bg=BG,
                fg=DARK,
                font=("Segoe UI", 12, "bold")
            ).pack(anchor="w")

            for r in rows[:4]:

                line = (
                    f"#{r['booking_id']} | "
                    f"{r['pickup_location'][:28]} → "
                    f"{r['drop_location'][:28]} | "
                    f"Rs.{r['customer_fare']} | "
                    f"{r['booking_status']}"
                )

                tk.Label(
                    box,
                    text=line,
                    bg=WHITE,
                    fg=TEXT,
                    anchor="w",
                    padx=10,
                    pady=7
                ).pack(fill="x", pady=2)

                if r["booking_status"] == "Offer Received":
                    self.show_offer_controls(
                        r["booking_id"]
                    )

        except Exception as exc:

            self.show_message(
                self.customer_error,
                self.customer_message_label,
                f"Could not load bookings: {exc}"
            )

        finally:
            if conn:
                conn.close()

    # ---------------- DRIVER OFFER CONTROLS ----------------

    def show_offer_controls(self, booking_id):

        conn = None

        try:

            conn = connect_db()
            cur = conn.cursor(dictionary=True)

            cur.execute(
                """
                SELECT offer_id, proposed_fare
                FROM fare_offers
                WHERE booking_id=%s
                AND offer_status='Pending'
                ORDER BY offer_id DESC
                LIMIT 1
                """,
                (booking_id,)
            )

            offer = cur.fetchone()

            if not offer:
                return

            row = tk.Frame(
                self.booking_list,
                bg=WHITE
            )

            row.pack(fill="x", pady=2)

            tk.Label(
                row,
                text=f"Driver offer: Rs. {offer['proposed_fare']}",
                bg=WHITE,
                fg=TEXT
            ).pack(side="left", padx=8)

            self.button(
                row,
                "ACCEPT",
                lambda: self.respond_offer(
                    offer["offer_id"],
                    booking_id,
                    True
                )
            ).pack(side="right", padx=4)

            self.button(
                row,
                "REJECT",
                lambda: self.respond_offer(
                    offer["offer_id"],
                    booking_id,
                    False
                ),
                color=DARK
            ).pack(side="right", padx=4)

        except Exception as exc:

            self.show_message(
                self.customer_error,
                self.customer_message_label,
                f"Could not load driver offer: {exc}"
            )

        finally:
            if conn:
                conn.close()

    # ---------------- ACCEPT OR REJECT OFFER ----------------

    def respond_offer(self, offer_id, booking_id, accept):

        conn = None

        try:

            conn = connect_db()
            cur = conn.cursor()

            if accept:

                cur.execute(
                    """
                    UPDATE fare_offers
                    SET offer_status='Accepted'
                    WHERE offer_id=%s
                    """,
                    (offer_id,)
                )

                cur.execute(
                    """
                    UPDATE bookings b
                    JOIN fare_offers f
                    ON b.booking_id=f.booking_id
                    SET b.agreed_fare=f.proposed_fare,
                        b.booking_status='Accepted'
                    WHERE b.booking_id=%s
                    AND f.offer_id=%s
                    """,
                    (booking_id, offer_id)
                )

                success_text = "Driver's fare offer accepted successfully."

            else:

                cur.execute(
                    """
                    UPDATE fare_offers
                    SET offer_status='Rejected'
                    WHERE offer_id=%s
                    """,
                    (offer_id,)
                )

                cur.execute(
                    """
                    UPDATE bookings
                    SET booking_status='Pending'
                    WHERE booking_id=%s
                    """,
                    (booking_id,)
                )

                success_text = "Driver's fare offer rejected."

            conn.commit()

            self.show_message(
                self.customer_error,
                self.customer_message_label,
                success_text,
                success=True
            )

        except Exception as exc:

            self.show_message(
                self.customer_error,
                self.customer_message_label,
                f"Could not respond to offer: {exc}"
            )

        finally:
            if conn:
                conn.close()

        self.my_bookings()

    # ---------------- DRIVER DASHBOARD ----------------

    def driver_dashboard(self):

        self.clear()
        self.topbar("Driver Dashboard")

        body = tk.Frame(
            self.root,
            bg=BG,
            padx=24,
            pady=20
        )

        body.pack(fill="both", expand=True)

        tk.Label(
            body,
            text="Available ride requests",
            bg=BG,
            fg=DARK,
            font=("Segoe UI", 20, "bold")
        ).pack(anchor="w", pady=(0, 12))

        self.driver_error = tk.StringVar()

        self.driver_message_label = tk.Label(
            body,
            textvariable=self.driver_error,
            bg=BG,
            fg=ERROR_COLOR
        )

        self.driver_message_label.pack(anchor="w")

        self.driver_rows = tk.Frame(
            body,
            bg=BG
        )

        self.driver_rows.pack(
            fill="both",
            expand=True
        )

        self.load_driver_bookings()

    # ---------------- LOAD AVAILABLE RIDES ----------------

    
    # ---------------- LOAD AVAILABLE RIDES ----------------

    def load_driver_bookings(self):

        conn = None

        try:

            for w in self.driver_rows.winfo_children():
                w.destroy()

            conn = connect_db()
            cur = conn.cursor(dictionary=True)

            cur.execute(
                """
                SELECT
                    b.*,
                    u.full_name AS customer_name,

                    (
                        SELECT fo.proposed_fare
                        FROM fare_offers fo
                        WHERE fo.booking_id = b.booking_id
                        AND fo.driver_id = %s
                        AND fo.offer_status = 'Pending'
                        ORDER BY fo.offer_id DESC
                        LIMIT 1
                    ) AS driver_offer

                FROM bookings b

                JOIN users u
                ON b.customer_id = u.user_id

                WHERE
                    b.booking_status = 'Pending'
                    OR (
                        b.booking_status = 'Offer Received'
                        AND b.driver_id = %s
                    )

                ORDER BY b.booking_id DESC
                """,
                (
                    self.user["user_id"],
                    self.user["user_id"]
                )
            )

            rows = cur.fetchall()

            if not rows:

                tk.Label(
                    self.driver_rows,
                    text="No available ride requests right now.",
                    bg=BG,
                    fg=MUTED
                ).pack(anchor="w")

            for r in rows:

                card = tk.Frame(
                    self.driver_rows,
                    bg=WHITE,
                    padx=16,
                    pady=12
                )

                card.pack(fill="x", pady=6)

                tk.Label(
                    card,
                    text=f"Ride #{r['booking_id']}  •  {r['customer_name']}",
                    bg=WHITE,
                    fg=DARK,
                    font=("Segoe UI", 12, "bold")
                ).pack(anchor="w")

                tk.Label(
                    card,
                    text=f"{r['pickup_location']} → {r['drop_location']}",
                    bg=WHITE,
                    fg=TEXT,
                    wraplength=850
                ).pack(anchor="w", pady=4)

                tk.Label(
                    card,
                    text=f"Distance: {r['distance_km']} km",
                    bg=WHITE,
                    fg=MUTED
                ).pack(anchor="w")

                # Show customer's original offer
                tk.Label(
                    card,
                    text=f"Customer's offer: Rs. {r['customer_fare']}",
                    bg=WHITE,
                    fg=TEXT,
                    font=("Segoe UI", 10, "bold")
                ).pack(anchor="w", pady=3)

                # Show driver's own counter-offer
                if r["driver_offer"] is not None:

                    tk.Label(
                        card,
                        text=f"Your counter-offer: Rs. {r['driver_offer']}",
                        bg=WHITE,
                        fg=PRIMARY,
                        font=("Segoe UI", 11, "bold")
                    ).pack(anchor="w", pady=3)

                    tk.Label(
                        card,
                        text="Waiting for customer response",
                        bg=WHITE,
                        fg=MUTED
                    ).pack(anchor="w")

                else:

                    actions = tk.Frame(
                        card,
                        bg=WHITE
                    )

                    actions.pack(anchor="e")

                    self.button(
                        actions,
                        "ACCEPT CUSTOMER FARE",
                        lambda bid=r["booking_id"], fare=r["customer_fare"]:
                        self.accept_customer_fare(bid, fare)
                    ).pack(side="left", padx=4)

                    offer = tk.Entry(
                        actions,
                        width=12
                    )

                    offer.pack(side="left", padx=5, ipady=6)

                    offer.insert(
                        0,
                        str(r["customer_fare"])
                    )

                    self.button(
                        actions,
                        "SEND COUNTER-OFFER",
                        lambda bid=r["booking_id"], e=offer, km=r["distance_km"]:
                        self.send_offer(bid, e.get(), km),
                        color=DARK
                    ).pack(side="left", padx=4)

        except Exception as exc:

            self.show_message(
                self.driver_error,
                self.driver_message_label,
                f"Could not load rides: {exc}"
            )

        finally:

            if conn:
                conn.close()

    # ---------------- ACCEPT CUSTOMER FARE ----------------

    def accept_customer_fare(self, booking_id, fare):

        conn = None

        try:

            conn = connect_db()
            cur = conn.cursor()

            cur.execute(
                """
                UPDATE bookings
                SET driver_id=%s,
                    agreed_fare=%s,
                    booking_status='Accepted'
                WHERE booking_id=%s
                AND booking_status IN ('Pending','Offer Received')
                """,
                (self.user["user_id"], fare, booking_id)
            )

            if cur.rowcount == 0:
                raise Exception("This ride is no longer available.")

            conn.commit()

            self.load_driver_bookings()

            self.show_message(
                self.driver_error,
                self.driver_message_label,
                "Ride accepted successfully!",
                success=True
            )

        except Exception as exc:

            self.show_message(
                self.driver_error,
                self.driver_message_label,
                f"Could not accept ride: {exc}"
            )

        finally:
            if conn:
                conn.close()

    # ---------------- SEND COUNTER OFFER ----------------

    def send_offer(self, booking_id, amount, distance):

        conn = None

        try:

            amount = float(amount)

            if not valid_fare(amount, distance):

                lim = calculate_fares(distance)

                self.show_message(
                    self.driver_error,
                    self.driver_message_label,
                    f"Counter-offer must be Rs. "
                    f"{lim['minimum']:.0f} to "
                    f"Rs. {lim['maximum']:.0f}."
                )
                return

            conn = connect_db()
            cur = conn.cursor()

            cur.execute(
                """
                INSERT INTO fare_offers
                (booking_id, driver_id, proposed_fare)
                VALUES (%s, %s, %s)
                """,
                (
                    booking_id,
                    self.user["user_id"],
                    amount
                )
            )

            cur.execute(
                """
                UPDATE bookings
                SET driver_id=%s,
                    booking_status='Offer Received'
                WHERE booking_id=%s
                """,
                (self.user["user_id"], booking_id)
            )

            conn.commit()

            self.load_driver_bookings()

            self.show_message(
                self.driver_error,
                self.driver_message_label,
                "Counter-offer sent successfully!",
                success=True
            )

        except ValueError:

            self.show_message(
                self.driver_error,
                self.driver_message_label,
                "Please enter a valid counter-offer."
            )

        except Exception as exc:

            self.show_message(
                self.driver_error,
                self.driver_message_label,
                f"Could not send counter-offer: {exc}"
            )

        finally:
            if conn:
                conn.close()

    # ---------------- ADMIN DASHBOARD ----------------

    def admin_dashboard(self):

        self.clear()
        self.topbar("Admin Dashboard")

        body = tk.Frame(
            self.root,
            bg=BG,
            padx=24,
            pady=20
        )

        body.pack(fill="both", expand=True)

        tk.Label(
            body,
            text="System overview",
            bg=BG,
            fg=DARK,
            font=("Segoe UI", 20, "bold")
        ).pack(anchor="w", pady=(0, 12))

        conn = None

        try:

            conn = connect_db()
            cur = conn.cursor(dictionary=True)

            cur.execute(
                """
                SELECT role, COUNT(*) AS total
                FROM users
                GROUP BY role
                """
            )

            users = cur.fetchall()

            cur.execute(
                """
                SELECT booking_status, COUNT(*) AS total
                FROM bookings
                GROUP BY booking_status
                """
            )

            bookings = cur.fetchall()

            cur.execute(
                """
                SELECT
                    b.booking_id,
                    c.full_name AS customer,
                    d.full_name AS driver,
                    b.pickup_location,
                    b.drop_location,
                    b.customer_fare,
                    b.agreed_fare,
                    b.booking_status
                FROM bookings b
                JOIN users c
                ON b.customer_id=c.user_id
                LEFT JOIN users d
                ON b.driver_id=d.user_id
                ORDER BY b.booking_id DESC
                LIMIT 100
                """
            )

            rows = cur.fetchall()

            summary = tk.Frame(
                body,
                bg=WHITE,
                padx=15,
                pady=12
            )

            summary.pack(fill="x", pady=6)

            tk.Label(
                summary,
                text="USERS",
                bg=WHITE,
                fg=PRIMARY,
                font=("Segoe UI", 10, "bold")
            ).pack(anchor="w")

            tk.Label(
                summary,
                text="   ".join(
                    f"{x['role'].title()}: {x['total']}"
                    for x in users
                ) or "No users",
                bg=WHITE,
                fg=TEXT
            ).pack(anchor="w")

            tk.Label(
                summary,
                text="BOOKINGS",
                bg=WHITE,
                fg=PRIMARY,
                font=("Segoe UI", 10, "bold")
            ).pack(anchor="w", pady=(8, 0))

            tk.Label(
                summary,
                text="   ".join(
                    f"{x['booking_status']}: {x['total']}"
                    for x in bookings
                ) or "No bookings",
                bg=WHITE,
                fg=TEXT
            ).pack(anchor="w")

            table = tk.Frame(body, bg=BG)
            table.pack(
                fill="both",
                expand=True,
                pady=12
            )

            cols = (
                "ID",
                "Customer",
                "Driver",
                "Pickup",
                "Drop",
                "Customer fare",
                "Agreed",
                "Status"
            )

            tree = ttk.Treeview(
                table,
                columns=cols,
                show="headings",
                height=15
            )

            for c in cols:
                tree.heading(c, text=c)
                tree.column(c, width=120, anchor="w")

            tree.pack(fill="both", expand=True)

            for r in rows:

                tree.insert(
                    "",
                    "end",
                    values=(
                        r["booking_id"],
                        r["customer"],
                        r["driver"] or "-",
                        r["pickup_location"][:18],
                        r["drop_location"][:18],
                        r["customer_fare"],
                        r["agreed_fare"] or "-",
                        r["booking_status"]
                    )
                )

        except Exception as exc:

            tk.Label(
                body,
                text=f"Admin dashboard error: {exc}",
                bg=BG,
                fg=ERROR_COLOR,
                font=("Segoe UI", 10)
            ).pack(anchor="w")


# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":

    root = tk.Tk()

    app = TaxiApp(root)

    root.mainloop()
