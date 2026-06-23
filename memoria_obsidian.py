import os
import re
from typing import Dict, List, Any, Set
from interfacce import IMemoryVault


class ObsidianVault(IMemoryVault):
    def __init__(self, path_vault: str):
        self.path_vault = path_vault

    def _leggi_file_sicuro(self, percorso: str) -> str:
        """Legge un file in sicurezza gestendo le eccezioni I/O"""
        try:
            with open(percorso, "r", encoding="utf-8-sig") as f:
                return f.read()
        except OSError:
            return ""

    def _raccogli_tutto_raw(self, testo: str, gia_letti: Set[str] = None) -> str:
        """Scansiona ricorsivamente i link [[Nota]] per estrarre il testo grezzo"""
        if gia_letti is None:
            gia_letti = set()

        links = re.findall(r'\[\[(.*?)]]', testo)
        testo_unito = testo

        for link in links:
            nome_nota = link.split('|')[0]
            if nome_nota not in gia_letti:
                gia_letti.add(nome_nota)
                percorso = os.path.join(self.path_vault, f"{nome_nota}.md")
                if os.path.exists(percorso):
                    contenuto = self._leggi_file_sicuro(percorso)
                    testo_unito += "\n" + self._raccogli_tutto_raw(contenuto, gia_letti)

        return testo_unito

    def _espandi_nodi_per_ia(self, testo: str, gia_letti: Set[str] = None) -> str:
        """Espande i link creando il prompt per l'IA, nascondendo i task completati"""
        if gia_letti is None:
            gia_letti = set()

        links = re.findall(r'\[\[(.*?)]]', testo)
        for link in links:
            nome_nota = link.split('|')[0]
            if nome_nota not in gia_letti:
                gia_letti.add(nome_nota)
                percorso = os.path.join(self.path_vault, f"{nome_nota}.md")

                if os.path.exists(percorso):
                    righe = self._leggi_file_sicuro(percorso).split('\n')
                    righe_pulite = []
                    for r in righe:
                        if "- [x]" in r:
                            continue  # Ignora i completati
                        r_pulita = r.replace("- [ ]", "- [Da fare]").strip()
                        if r_pulita:
                            righe_pulite.append(r_pulita)

                    contenuto_nota = "\n".join(righe_pulite)
                    contenuto_nota = self._espandi_nodi_per_ia(contenuto_nota, gia_letti)
                    testo = testo.replace(f"[[{link}]]", f"\n--- Contenuto di {nome_nota} ---\n{contenuto_nota}\n")

        return testo

    def _conta_tasks_per_saluto(self, testo_saluto: str) -> str:
        """Sostituisce i link nel saluto con il conteggio testuale dei task"""
        links = re.findall(r'\[\[(.*?)]]', testo_saluto)
        for link in links:
            nome_nota = link.split('|')[0]
            percorso = os.path.join(self.path_vault, f"{nome_nota}.md")

            count = 0
            if os.path.exists(percorso):
                righe = self._leggi_file_sicuro(percorso).split('\n')
                for r in righe:
                    if "- [ ]" in r:
                        count += 1

            if count == 0:
                sostituzione = "Non ci sono attività in sospeso."
            elif count == 1:
                sostituzione = "Hai una attività da completare."
            else:
                sostituzione = f"Hai {count} attività da completare."

            testo_saluto = testo_saluto.replace(f"[[{link}]]", sostituzione)
        return testo_saluto

    def ottieni_configurazione(self) -> Dict[str, Any]:
        """Implementazione del contratto: Restituisce il dizionario di configurazione"""
        config_path = os.path.join(self.path_vault, "Jarvis_Config.md")
        config_data = {
            "saluto_mattina": "Buongiorno.", "saluto_pomeriggio": "Buon pomeriggio.",
            "saluto_sera": "Buonasera.", "sleep_word": "riposati", "congedo": "A presto.",
            "istruzioni_ia": ""
        }

        if os.path.exists(config_path):
            raw_base = self._leggi_file_sicuro(config_path)
            raw_completo = self._raccogli_tutto_raw(raw_base, {"Jarvis_Config"})

            def estrai(chiave):
                m = re.search(rf'{chiave}:\s*(.*)', raw_completo)
                return m.group(1).strip() if m else None

            mapping = {
                "Saluto_Mattina": "saluto_mattina", "Saluto_Pomeriggio": "saluto_pomeriggio",
                "Saluto_Sera": "saluto_sera", "Sleep Word": "sleep_word", "Congedo": "congedo"
            }

            for label, key in mapping.items():
                val = estrai(label)
                if val:
                    if "saluto" in key:
                        config_data[key] = self._conta_tasks_per_saluto(val)
                    else:
                        config_data[key] = val

            testo_ia_espanso = self._espandi_nodi_per_ia(raw_base, {"Jarvis_Config"})
            regola_task = "\nREGOLE TASK: Se l'utente chiede 'quali sono' le attività, leggigli l'elenco segnato con [Da fare]."
            config_data["istruzioni_ia"] = testo_ia_espanso.strip() + regola_task

        return config_data

    def ottieni_tasks_attivi(self) -> List[str]:
        """Implementazione del contratto: Restituisce la lista pulita dei task per la UI"""
        path_tasks = os.path.join(self.path_vault, "tasklist.md")
        task_attivi = []
        if os.path.exists(path_tasks):
            righe = self._leggi_file_sicuro(path_tasks).split('\n')
            for linea in righe:
                if "- [ ]" in linea:
                    task_attivi.append(linea.replace("- [ ]", "").strip())
        return task_attivi