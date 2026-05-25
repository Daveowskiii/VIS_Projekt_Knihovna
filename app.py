from flask import Flask, render_template, request, redirect, url_for
import database

app = Flask(__name__)

@app.template_filter('datum')
def datum_format(value):
    if not value:
        return '—'
    try:
        from datetime import datetime
        d = datetime.strptime(str(value), '%Y-%m-%d')
        return d.strftime('%d.%m.%Y')
    except:
        return value

@app.route('/')
def index():
    stats = database.get_stats()
    po_terminu = database.get_po_terminu()
    return render_template('index.html', stats=stats, po_terminu=po_terminu)

@app.route('/knihy')
def knihy():
    hledat = request.args.get('hledat', '')
    seznam = database.get_knihy(hledat)
    ctenari = database.get_ctenari()
    return render_template('knihy.html', knihy=seznam, hledat=hledat, ctenari=ctenari)

@app.route('/knihy/pridat', methods=['POST'])
def pridat_knihu():
    database.pridat_knihu(request.form['nazev'], request.form['autor'], request.form['rok'])
    return redirect(url_for('knihy'))

@app.route('/knihy/smazat/<int:id>')
def smazat_knihu(id):
    database.smazat_knihu(id)
    return redirect(url_for('knihy'))

@app.route('/knihy/pujcit/<int:kniha_id>', methods=['POST'])
def pujcit_knihu(kniha_id):
    database.pridat_vypujcku(request.form['ctenar_id'], kniha_id)
    return redirect(url_for('knihy'))

@app.route('/ctenari')
def ctenari():
    hledat = request.args.get('hledat', '')
    seznam = database.get_ctenari(hledat)
    return render_template('ctenari.html', ctenari=seznam, hledat=hledat)

@app.route('/ctenari/pridat', methods=['POST'])
def pridat_ctenare():
    database.pridat_ctenare(request.form['jmeno'], request.form['email'], request.form.get('telefon', ''))
    return redirect(url_for('ctenari'))

@app.route('/ctenari/smazat/<int:id>')
def smazat_ctenare(id):
    database.smazat_ctenare(id)
    return redirect(url_for('ctenari'))

@app.route('/vypujcky')
def vypujcky():
    hledat = request.args.get('hledat', '')
    filtr = request.args.get('filtr', 'vse')
    seznam = database.get_vypujcky(hledat, filtr)
    ctenari = database.get_ctenari()
    dostupne_knihy = database.get_dostupne_knihy()
    return render_template('vypujcky.html', vypujcky=seznam, ctenari=ctenari,
                           dostupne_knihy=dostupne_knihy, hledat=hledat, filtr=filtr)

@app.route('/vypujcky/pridat', methods=['POST'])
def pridat_vypujcku():
    database.pridat_vypujcku(request.form['ctenar_id'], request.form['kniha_id'])
    return redirect(url_for('vypujcky'))

@app.route('/vypujcky/vratit/<int:id>')
def vratit_knihu(id):
    database.vratit_knihu(id)
    return redirect(url_for('vypujcky'))

@app.route('/vypujcky/vratit_knihu/<int:kniha_id>')
def vratit_knihu_podle_knihy(kniha_id):
    database.vratit_knihu_podle_knihy(kniha_id)
    return redirect(url_for('knihy'))

@app.route('/vypujcky/smazat/<int:id>')
def smazat_vypujcku(id):
    database.smazat_vypujcku(id)
    return redirect(url_for('vypujcky'))

if __name__ == '__main__':
    database.init_db()
    import data
    data.nacti_ukazkova_data()
    app.run(debug=True)