"""Simulador del wearable de la Maria (SLW-20931).

Envia mesures a l'API: unes de normals i unes altres fora de llindar perquè
salti l'alarma. Només fa servir la llibreria estàndard.

    python simulator/wearable_sim.py
    python simulator/wearable_sim.py --url http://127.0.0.1:8000 --pausa 2
"""
import argparse
import json
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta

SERIE = "SLW-20931"

# (constant, valor, unitats, descripció)
ESCENARI = [
    ("freq_cardiaca", 74,  "bpm",    "normal"),
    ("oxigen",        97,  "% SpO2", "normal"),
    ("freq_cardiaca", 128, "bpm",    "FC alta -> risc MITJA (metge + cuidador)"),
    ("oxigen",        90,  "% SpO2", "oxigen baix -> risc MITJA"),
    ("freq_cardiaca", 150, "bpm",    "FC molt alta -> risc ALT (+ 112)"),
    ("oxigen",        85,  "% SpO2", "oxigen crític -> risc ALT (+ 112)"),
]


def enviar(url: str, cos: dict) -> dict:
    peticio = urllib.request.Request(
        f"{url}/mesures", data=json.dumps(cos).encode("utf-8"),
        headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(peticio) as resposta:
            return json.loads(resposta.read())
    except urllib.error.HTTPError as e:
        return {"error": e.code, "detall": e.read().decode("utf-8")}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--url", default="http://127.0.0.1:8000")
    p.add_argument("--pausa", type=float, default=1.0, help="segons entre mesures")
    args = p.parse_args()

    inici = datetime.now().astimezone().replace(microsecond=0)
    for i, (constant, valor, unitats, descripcio) in enumerate(ESCENARI):
        # Una mesura per segon com a mínim: la clau (dispositiu+constant+hora) ha de ser única.
        quan = inici + timedelta(seconds=i)
        resposta = enviar(args.url, {"numero_serie": SERIE, "constant_nom": constant,
                                     "data_hora": quan.isoformat(), "valors": [valor],
                                     "unitats": unitats})
        if "error" in resposta:
            print(f"{constant:14} {valor:>5} {unitats:7} ERROR {resposta['error']}: {resposta['detall']}")
        else:
            tipus = [a["tipus"] for a in resposta["alertes"]] or "cap alerta"
            print(f"{constant:14} {valor:>5} {unitats:7} risc={resposta['risc']}  {tipus}   <- {descripcio}")
        time.sleep(args.pausa)


if __name__ == "__main__":
    main()
