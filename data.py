import database

def nacti_ukazkova_data():
    conn = database.get_conn()
    c = conn.cursor()

    # Přidej knihy jen pokud je databáze prázdná
    pocet = c.execute('SELECT COUNT(*) FROM knihy').fetchone()[0]
    if pocet > 0:
        conn.close()
        return

    knihy = [
        ('Babička', 'Božena Němcová', 1855),
        ('Válka s Mloky', 'Karel Čapek', 1936),
        ('R.U.R.', 'Karel Čapek', 1921),
        ('Krakatit', 'Karel Čapek', 1924),
        ('Osudy dobrého vojáka Švejka', 'Jaroslav Hašek', 1923),
        ('Malý princ', 'Antoine de Saint-Exupéry', 1943),
        ('Harry Potter a Kámen mudrců', 'J.K. Rowling', 1997),
        ('Pán prstenů: Společenstvo prstenu', 'J.R.R. Tolkien', 1954),
        ('1984', 'George Orwell', 1949),
        ('Stopařův průvodce po Galaxii', 'Douglas Adams', 1979),
        ('Duna', 'Frank Herbert', 1965),
        ('Spalovač mrtvol', 'Ladislav Fuks', 1967),
        ('Farma zvířat', 'George Orwell', 1945),
        ('Bílá nemoc', 'Karel Čapek', 1937),
        ('Zaklínač: Poslední přání', 'Andrzej Sapkowski', 1993),
        ('Ostře sledované vlaky', 'Bohumil Hrabal', 1965),
        ('Pýcha a předsudek', 'Jane Austenová', 1813),
        ('Kmotr', 'Mario Puzo', 1969)
    ]

    ctenari = [
        ('Jan Novák', 'jan.novak@email.cz', '777 111 222'),
        ('Marie Svobodová', 'marie.svoboda@seznam.cz', '603 222 333'),
        ('Petr Dvořák', 'petr.dvorak@gmail.com', '721 333 444'),
        ('Lucie Procházková', 'lucie.p@email.cz', '734 444 555'),
        ('Tomáš Krejčí', 'tomas.krejci@seznam.cz', '608 555 666'),
        ('Anna Kučerová', 'anna.kucerova@gmail.com', '733 666 777'),
        ('Martin Veselý', 'm.vesely@seznam.cz', '602 777 888'),
        ('Eva Němcová', 'eva.nemcova@email.cz', '775 888 999'),
        ('Jiří Horák', 'horak.jiri@centrum.cz', '724 999 000'),
        ('Kateřina Černá', 'katka.cerna@gmail.com', '605 000 111')
    ]

    for nazev, autor, rok in knihy:
        c.execute("INSERT INTO knihy (nazev, autor, rok, stav) VALUES (?, ?, ?, 'dostupna')",
                  (nazev, autor, rok))

    for jmeno, email, telefon in ctenari:
        c.execute('INSERT INTO ctenari (jmeno, email, telefon) VALUES (?, ?, ?)',
                  (jmeno, email, telefon))

    conn.commit()
    conn.close()
    print('✅ Ukázková data načtena!')