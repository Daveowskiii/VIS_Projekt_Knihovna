import sqlite3

DB = 'knihovna.db'

def get_conn():
    return sqlite3.connect(DB)

def init_db():
    conn = get_conn()
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS knihy (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nazev TEXT NOT NULL,
        autor TEXT NOT NULL,
        rok INTEGER,
        stav TEXT DEFAULT 'dostupna'
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS ctenari (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        jmeno TEXT NOT NULL,
        email TEXT NOT NULL,
        telefon TEXT,
        datum_registrace DATE DEFAULT CURRENT_DATE
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS vypujcky (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        kniha_id INTEGER,
        ctenar_id INTEGER,
        datum_vypujcky DATE DEFAULT CURRENT_DATE,
        datum_vraceni DATE,
        stav TEXT DEFAULT 'pujcena',
        FOREIGN KEY (kniha_id) REFERENCES knihy(id),
        FOREIGN KEY (ctenar_id) REFERENCES ctenari(id)
    )''')
    conn.commit()
    conn.close()

def get_stats():
    conn = get_conn()
    c = conn.cursor()
    knihy = c.execute('SELECT COUNT(*) FROM knihy').fetchone()[0]
    ctenari = c.execute('SELECT COUNT(*) FROM ctenari').fetchone()[0]
    vypujcky = c.execute("SELECT COUNT(*) FROM vypujcky WHERE stav='pujcena'").fetchone()[0]
    po_terminu = c.execute("""
        SELECT COUNT(*) FROM vypujcky
        WHERE stav='pujcena' AND date(datum_vypujcky, '+14 days') < date('now')
    """).fetchone()[0]
    conn.close()
    return {'knihy': knihy, 'ctenari': ctenari, 'vypujcky': vypujcky, 'po_terminu': po_terminu}

def get_knihy(hledat=''):
    conn = get_conn()
    c = conn.cursor()
    sql = """
        SELECT knihy.id, knihy.nazev, knihy.autor, knihy.rok, knihy.stav,
               ctenari.jmeno, date(vypujcky.datum_vypujcky, '+14 days')
        FROM knihy
        LEFT JOIN vypujcky ON knihy.id = vypujcky.kniha_id AND vypujcky.stav='pujcena'
        LEFT JOIN ctenari ON vypujcky.ctenar_id = ctenari.id
    """
    if hledat:
        result = c.execute(sql + " WHERE knihy.nazev LIKE ? OR knihy.autor LIKE ? ORDER BY knihy.nazev COLLATE NOCASE",
                           ('%'+hledat+'%', '%'+hledat+'%')).fetchall()
    else:
        result = c.execute(sql + " ORDER BY knihy.nazev COLLATE NOCASE").fetchall()
    conn.close()
    return result

def pridat_knihu(nazev, autor, rok):
    conn = get_conn()
    c = conn.cursor()
    c.execute("INSERT INTO knihy (nazev, autor, rok, stav) VALUES (?, ?, ?, 'dostupna')", (nazev, autor, rok))
    conn.commit()
    conn.close()

def smazat_knihu(id):
    conn = get_conn()
    c = conn.cursor()
    c.execute('DELETE FROM knihy WHERE id=?', (id,))
    conn.commit()
    conn.close()

def get_ctenari(hledat=''):
    conn = get_conn()
    c = conn.cursor()
    if hledat:
        ctenari = c.execute("""
            SELECT id, jmeno, email, telefon, datum_registrace FROM ctenari
            WHERE jmeno LIKE ? OR email LIKE ?
            ORDER BY ctenari.jmeno COLLATE NOCASE
        """, ('%'+hledat+'%', '%'+hledat+'%')).fetchall()
    else:
        ctenari = c.execute("SELECT id, jmeno, email, telefon, datum_registrace FROM ctenari").fetchall()
    result = []
    for ctenar in ctenari:
        knihy = c.execute("""
            SELECT knihy.nazev, date(vypujcky.datum_vypujcky, '+14 days')
            FROM vypujcky
            JOIN knihy ON vypujcky.kniha_id = knihy.id
            WHERE vypujcky.ctenar_id = ? AND vypujcky.stav = 'pujcena'
        """, (ctenar[0],)).fetchall()
        result.append((*ctenar, knihy))
    conn.close()
    return result

def pridat_ctenare(jmeno, email, telefon):
    conn = get_conn()
    c = conn.cursor()
    c.execute('INSERT INTO ctenari (jmeno, email, telefon) VALUES (?, ?, ?)', (jmeno, email, telefon))
    conn.commit()
    conn.close()

def smazat_ctenare(id):
    conn = get_conn()
    c = conn.cursor()
    c.execute('DELETE FROM ctenari WHERE id=?', (id,))
    conn.commit()
    conn.close()

def get_vypujcky(hledat='', filtr='vse'):
    conn = get_conn()
    c = conn.cursor()

    if filtr == 'pujcene':
        stav_where = "AND vypujcky.stav = 'pujcena' AND date(vypujcky.datum_vypujcky, '+14 days') >= date('now')"
        order = "ORDER BY vypujcky.datum_vypujcky ASC"
    elif filtr == 'vracene':
        stav_where = "AND vypujcky.stav = 'vracena'"
        order = "ORDER BY vypujcky.datum_vraceni DESC"
    elif filtr == 'po_terminu':
        stav_where = "AND vypujcky.stav = 'pujcena' AND date(vypujcky.datum_vypujcky, '+14 days') < date('now')"
        order = "ORDER BY vypujcky.datum_vypujcky ASC"
    else:
        stav_where = ""
        order = """ORDER BY
            CASE
                WHEN vypujcky.stav='pujcena' AND date(vypujcky.datum_vypujcky,'+14 days') < date('now') THEN 1
                WHEN vypujcky.stav='pujcena' THEN 2
                ELSE 3
            END, vypujcky.datum_vypujcky ASC"""

    sql = f"""
        SELECT vypujcky.id, ctenari.jmeno, knihy.nazev,
               vypujcky.datum_vypujcky, vypujcky.datum_vraceni, vypujcky.stav,
               CAST(julianday('now') - julianday(vypujcky.datum_vypujcky) AS INTEGER)
        FROM vypujcky
        JOIN ctenari ON vypujcky.ctenar_id = ctenari.id
        JOIN knihy ON vypujcky.kniha_id = knihy.id
        WHERE 1=1 {stav_where}
    """
    if hledat:
        sql += " AND (ctenari.jmeno LIKE ? OR knihy.nazev LIKE ?)"
        result = c.execute(sql + " " + order, ('%'+hledat+'%', '%'+hledat+'%')).fetchall()
    else:
        result = c.execute(sql + " " + order).fetchall()
    conn.close()
    return result

def get_dostupne_knihy():
    conn = get_conn()
    c = conn.cursor()
    result = c.execute("SELECT id, nazev, autor FROM knihy WHERE stav='dostupna' ORDER BY nazev").fetchall()
    conn.close()
    return result

def pridat_vypujcku(ctenar_id, kniha_id):
    conn = get_conn()
    c = conn.cursor()
    c.execute("INSERT INTO vypujcky (kniha_id, ctenar_id, stav) VALUES (?, ?, 'pujcena')", (kniha_id, ctenar_id))
    c.execute("UPDATE knihy SET stav='pujcena' WHERE id=?", (kniha_id,))
    conn.commit()
    conn.close()

def vratit_knihu(vypujcka_id):
    conn = get_conn()
    c = conn.cursor()
    kniha = c.execute("SELECT kniha_id FROM vypujcky WHERE id=?", (vypujcka_id,)).fetchone()
    c.execute("UPDATE vypujcky SET stav='vracena', datum_vraceni=DATE('now') WHERE id=?", (vypujcka_id,))
    c.execute("UPDATE knihy SET stav='dostupna' WHERE id=?", (kniha[0],))
    conn.commit()
    conn.close()

def vratit_knihu_podle_knihy(kniha_id):
    conn = get_conn()
    c = conn.cursor()
    vypujcka = c.execute("SELECT id FROM vypujcky WHERE kniha_id=? AND stav='pujcena'", (kniha_id,)).fetchone()
    if vypujcka:
        c.execute("UPDATE vypujcky SET stav='vracena', datum_vraceni=DATE('now') WHERE id=?", (vypujcka[0],))
        c.execute("UPDATE knihy SET stav='dostupna' WHERE id=?", (kniha_id,))
        conn.commit()
    conn.close()

def smazat_vypujcku(id):
    conn = get_conn()
    c = conn.cursor()
    vypujcka = c.execute("SELECT kniha_id, stav FROM vypujcky WHERE id=?", (id,)).fetchone()
    if vypujcka and vypujcka[1] == 'pujcena':
        c.execute("UPDATE knihy SET stav='dostupna' WHERE id=?", (vypujcka[0],))
    c.execute('DELETE FROM vypujcky WHERE id=?', (id,))
    conn.commit()
    conn.close()

def get_po_terminu():
    conn = get_conn()
    c = conn.cursor()
    result = c.execute("""
        SELECT vypujcky.id, ctenari.jmeno, ctenari.telefon, knihy.nazev,
               vypujcky.datum_vypujcky,
               CAST(julianday('now') - julianday(vypujcky.datum_vypujcky) AS INTEGER)
        FROM vypujcky
        JOIN ctenari ON vypujcky.ctenar_id = ctenari.id
        JOIN knihy ON vypujcky.kniha_id = knihy.id
        WHERE vypujcky.stav='pujcena' AND date(vypujcky.datum_vypujcky, '+14 days') < date('now')
        ORDER BY vypujcky.datum_vypujcky ASC
    """).fetchall()
    conn.close()
    return result