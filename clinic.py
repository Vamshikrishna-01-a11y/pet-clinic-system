import mysql.connector
from datetime import date

# Database connection
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="yourpassord",
    database="pet_clinic"
)
cur = conn.cursor()


class Clinic:

    def setup(self):
        try:
            cur.execute("""
                create table if not exists users (
                    username varchar(50),
                    password varchar(50),
                    role varchar(20)
                )
            """)

            cur.execute("""
                create table if not exists owners (
                    id int auto_increment primary key,
                    name varchar(50),
                    phone varchar(20)
                )
            """)

            cur.execute("""
                create table if not exists pets (
                    id int auto_increment primary key,
                    name varchar(50),
                    species varchar(20),
                    owner_id int
                )
            """)

            cur.execute("""
                create table if not exists health_records (
                    id int auto_increment primary key,
                    pet_id int,
                    diagnosis varchar(100),
                    medicine varchar(100),
                    diet varchar(100),
                    visit_date date
                )
            """)

            cur.execute("""
                create table if not exists bills (
                    id int auto_increment primary key,
                    pet_id int,
                    amount float,
                    status varchar(20)
                )
            """)

            cur.execute("select * from users")
            if not cur.fetchall():
                cur.execute("insert into users values (%s,%s,%s)", ("admin", "admin123", "Admin"))
                cur.execute("insert into users values (%s,%s,%s)", ("doctor", "doc123", "Doctor"))
                cur.execute("insert into users values (%s,%s,%s)", ("reception", "rec123", "Receptionist"))
                conn.commit()

        except Exception as e:
            print("Setup Error:", e)

    def login(self):
        print("\nLogin")
        user = input("Username: ")
        pwd = input("Password: ")

        cur.execute(
            "select role from users where username=%s and password=%s",
            (user, pwd)
        )
        row = cur.fetchone()

        if row:
            print(f"Login Success! Role: {row[0]}")
            return row[0]
        print("Wrong username or password.")
        return None

    def add_owner(self):
        n = input("Owner Name: ")
        p = input("Phone: ")
        cur.execute("insert into owners (name, phone) values (%s,%s)", (n, p))
        conn.commit()
        print("Owner Added.")

    def add_pet(self):
        cur.execute("select * from owners")
        for r in cur.fetchall():
            print(f"ID: {r[0]} | Name: {r[1]}")

        oid = input("Enter Owner ID: ")
        n = input("Pet Name: ")
        s = input("Species (Dog/Cat): ")

        cur.execute(
            "insert into pets (name, species, owner_id) values (%s,%s,%s)",
            (n, s, oid)
        )
        conn.commit()
        print("Pet Added.")

    def add_health_record(self):
        pid = input("Enter Pet ID: ")
        diag = input("Diagnosis: ")
        med = input("Medicine: ")
        diet = input("Diet: ")

        cur.execute(
            "insert into health_records (pet_id, diagnosis, medicine, diet, visit_date) values (%s,%s,%s,%s,%s)",
            (pid, diag, med, diet, date.today())
        )
        conn.commit()
        print("Health Record Saved.")

    def view_pet_history(self):
        pid = input("Enter Pet ID: ")
        cur.execute("select * from health_records where pet_id=%s", (pid,))
        rows = cur.fetchall()

        if not rows:
            print("No records found.")
            return

        for r in rows:
            print(f"\nDate: {r[5]}")
            print(f"Condition: {r[2]}")
            print(f"Medicine: {r[3]}")
            print(f"Diet: {r[4]}")

    def generate_bill(self):
        pid = input("Enter Pet ID: ")
        amt = input("Total Bill Amount: ")

        cur.execute(
            "insert into bills (pet_id, amount, status) values (%s,%s,'Unpaid')",
            (pid, amt)
        )
        conn.commit()
        print("Bill Generated.")

    def view_bills(self):
        cur.execute("select * from bills")
        for r in cur.fetchall():
            print(f"Bill ID:{r[0]} | Pet:{r[1]} | Amount:{r[2]} | Status:{r[3]}")


def main():
    system = Clinic()
    system.setup()

    role = system.login()
    if not role:
        return

    while True:
        print(f"\nMenu ({role})")

        if role == "Admin":
            print("1. Add Owner\n2. Add Pet\n3. View History\n4. View Bills")
        elif role == "Doctor":
            print("1. Add Health Record\n2. View Pet History")
        elif role == "Receptionist":
            print("1. Add Owner\n2. Add Pet\n3. Generate Bill")

        print("0. Exit")
        choice = input("Choice: ")

        if choice == "0":
            break

        if role == "Admin":
            if choice == "1": system.add_owner()
            elif choice == "2": system.add_pet()
            elif choice == "3": system.view_pet_history()
            elif choice == "4": system.view_bills()

        elif role == "Doctor":
            if choice == "1": system.add_health_record()
            elif choice == "2": system.view_pet_history()

        elif role == "Receptionist":
            if choice == "1": system.add_owner()
            elif choice == "2": system.add_pet()
            elif choice == "3": system.generate_bill()

    conn.close()


if __name__ == "__main__":
    main()
