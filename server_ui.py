import logging
from flask import Flask, render_template, jsonify
from interfacce import IMemoryVault


class JarvisWebController:
    """Controller per l'interfaccia web (Stark Console)"""

    def __init__(self, vault: IMemoryVault):
        # Iniezione della dipendenza: il controller conosce il vault tramite l'interfaccia
        self.vault = vault
        self.app = Flask(__name__)

        # Stato condiviso in RAM (spento, ascolto, parlo)
        self.stato_corrente = "spento"

        self._setup_routes()

    def _setup_routes(self):
        @self.app.route('/')
        def index():
            # Ritorna l'interfaccia UI. Flask la cercherà automaticamente nella cartella 'templates'
            return render_template('interface.html')

        @self.app.route('/status')
        def status():
            # Endpoint chiamato ogni 200ms dal JS dell'interfaccia
            return self.stato_corrente

        @self.app.route('/get_tasks_json')
        def get_tasks_json():
            # Richiede i task puliti al livello dati e li restituisce in formato JSON
            tasks = self.vault.ottieni_tasks_attivi()
            return jsonify(tasks)

    def cambia_stato(self, nuovo_stato: str):
        """Metodo thread-safe per aggiornare l'animazione della UI"""
        if nuovo_stato in ["spento", "ascolto", "parlo"]:
            self.stato_corrente = nuovo_stato

    def avvia_server(self, porta: int = 5000):
        """Avvia il server Flask bloccando il thread corrente"""
        # Nascondiamo i log HTTP standard di Flask per non sporcare la console di Jarvis
        log = logging.getLogger('werkzeug')
        log.setLevel(logging.ERROR)

        print(f"🌐 Interfaccia Stark online sulla porta {porta}")
        self.app.run(port=porta, debug=False, use_reloader=False)